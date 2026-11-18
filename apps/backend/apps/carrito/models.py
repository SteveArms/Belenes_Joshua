from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

CANTIDAD_MINIMA = 1
CANTIDAD_MAXIMA = 10


class EstadoCarrito(models.TextChoices):
    ACTIVO = "activo", "Activo"
    CONVERTIDO = "convertido", "Convertido en pedido"
    ABANDONADO = "abandonado", "Abandonado"


class Carrito(models.Model):
    usuario_id = models.PositiveBigIntegerField("id de usuario", null=True, blank=True)
    token_invitado = models.UUIDField("token de invitado", null=True, blank=True, unique=True)
    estado = models.CharField(
        "estado",
        max_length=12,
        choices=EstadoCarrito.choices,
        default=EstadoCarrito.ACTIVO,
        db_index=True,
    )
    fecha_creacion = models.DateTimeField("fecha de creación", auto_now_add=True)
    fecha_actualizacion = models.DateTimeField("fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "carrito"
        verbose_name_plural = "carritos"
        ordering = ["-fecha_actualizacion", "-id"]
        indexes = [models.Index(fields=["usuario_id"], name="carrito_usuario_idx")]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(usuario_id__isnull=False, token_invitado__isnull=True)
                | models.Q(usuario_id__isnull=True, token_invitado__isnull=False),
                name="carrito_usuario_o_invitado",
                violation_error_message=(
                    "El carrito debe pertenecer a un usuario o a un invitado, no a ambos."
                ),
            ),
            models.UniqueConstraint(
                fields=["usuario_id"],
                condition=models.Q(estado=EstadoCarrito.ACTIVO),
                name="carrito_un_activo_por_usuario",
                violation_error_message="El usuario ya tiene un carrito activo.",
            ),
        ]

    def __str__(self):
        dueno = f"usuario {self.usuario_id}" if self.usuario_id else "invitado"
        return f"Carrito {self.pk} ({dueno})"

    @property
    def es_de_invitado(self):
        return self.usuario_id is None


class ItemCarrito(models.Model):
    carrito = models.ForeignKey(
        Carrito, on_delete=models.CASCADE, related_name="items", verbose_name="carrito"
    )
    variante_id = models.PositiveBigIntegerField("id de variante", db_index=True)
    cantidad = models.PositiveSmallIntegerField(
        "cantidad",
        default=CANTIDAD_MINIMA,
        validators=[MinValueValidator(CANTIDAD_MINIMA), MaxValueValidator(CANTIDAD_MAXIMA)],
    )
    precio_al_agregar = models.DecimalField(
        "precio al agregar",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    fecha_agregado = models.DateTimeField("fecha en que se agregó", auto_now_add=True)

    class Meta:
        verbose_name = "ítem del carrito"
        verbose_name_plural = "ítems del carrito"
        ordering = ["fecha_agregado", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["carrito", "variante_id"],
                name="item_carrito_variante_unica",
                violation_error_message="Esa variante ya está en el carrito.",
            ),
            models.CheckConstraint(
                condition=models.Q(cantidad__gte=CANTIDAD_MINIMA, cantidad__lte=CANTIDAD_MAXIMA),
                name="item_carrito_cantidad_valida",
                violation_error_message=(
                    f"La cantidad debe estar entre {CANTIDAD_MINIMA} y {CANTIDAD_MAXIMA}."
                ),
            ),
        ]

    def __str__(self):
        return f"{self.cantidad} × variante {self.variante_id}"
