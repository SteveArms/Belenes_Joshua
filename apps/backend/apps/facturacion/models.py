import uuid
from decimal import Decimal

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models, transaction
from django.db.models import F, Q
from django.utils import timezone

from apps.core import revalidacion

CLAVE_CACHE_CONFIGURACION = "facturacion:configuracion_tienda"
ETIQUETA_FRONTEND_CONFIGURACION = "configuracion"
PREFIJO_CODIGO = "BJ"

validar_whatsapp = RegexValidator(
    r"^\d{8,15}$",
    "Escribe el número en formato internacional, solo dígitos y sin +. Ej.: 51987654321.",
)
validar_telefono = RegexValidator(r"^9\d{8}$", "El teléfono debe tener 9 dígitos y empezar con 9.")
validar_telefono_contacto = RegexValidator(
    r"^\+?[\d ()-]{6,20}$",
    "Escribe solo números, espacios, guiones o paréntesis. Ej.: 987 654 321 o (054) 123456.",
)
validar_mapa_embed = RegexValidator(
    r"^https://www\.google\.com/maps/embed",
    "Pega el enlace de «Insertar un mapa» de Google Maps: empieza con "
    "https://www.google.com/maps/embed.",
    # Con el código por defecto ("invalid"), el formulario lo cambia por "Introduzca una URL válida".
    code="mapa_no_valido",
)
validar_enlace_google_maps = RegexValidator(
    r"^https://(maps\.app\.goo\.gl/|goo\.gl/maps/|(www\.)?google\.com(\.[a-z]{2})?/maps(?!/embed)"
    r"|maps\.google\.com(\.[a-z]{2})?/)",
    "Pega el enlace de «Compartir > Copiar enlace» de Google Maps. Ej.: "
    "https://maps.app.goo.gl/… (el de «Insertar un mapa» va en el campo del mapa).",
    code="enlace_maps_no_valido",
)
NO_NEGATIVO = MinValueValidator(Decimal("0.00"))


class ConfiguracionTienda(models.Model):
    numero_whatsapp = models.CharField(
        "número de WhatsApp",
        max_length=15,
        validators=[validar_whatsapp],
        help_text="Formato internacional, solo dígitos. Ej.: 51987654321.",
    )
    costo_envio_domicilio = models.DecimalField(
        "costo de envío a domicilio",
        max_digits=10,
        decimal_places=2,
        default=Decimal("20.00"),
        validators=[NO_NEGATIVO],
    )
    horas_reserva = models.PositiveSmallIntegerField(
        "horas de reserva",
        default=48,
        validators=[MinValueValidator(1)],
        help_text="Tiempo que un pedido pendiente reserva el stock antes de vencer.",
    )
    direccion_local = models.CharField("dirección del local", max_length=255)
    horario_atencion = models.CharField("horario de atención", max_length=255)
    referencia_local = models.CharField("referencia del local", max_length=255)
    mensaje_adicional_whatsapp = models.TextField(
        "mensaje adicional de WhatsApp",
        blank=True,
        help_text="Se agrega al final del mensaje del pedido.",
    )
    max_pedidos_pendientes_por_telefono = models.PositiveSmallIntegerField(
        "máximo de pedidos pendientes por teléfono",
        default=3,
        validators=[MinValueValidator(1)],
    )
    meta_ventas_mensual = models.DecimalField(
        "meta de ventas mensual",
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[NO_NEGATIVO],
        help_text="Opcional. Se muestra como indicador en el panel de administración.",
    )
    telefono_contacto = models.CharField(
        "teléfono de contacto",
        max_length=20,
        blank=True,
        validators=[validar_telefono_contacto],
    )
    email_contacto = models.EmailField("email de contacto", blank=True)
    url_facebook = models.URLField("Facebook", blank=True)
    url_instagram = models.URLField("Instagram", blank=True)
    url_tiktok = models.URLField("TikTok", blank=True)
    url_mapa_embed = models.URLField(
        "mapa de Google Maps",
        max_length=1000,
        blank=True,
        validators=[validar_mapa_embed],
        help_text="En Google Maps: Compartir > Insertar un mapa, y copia solo el enlace del src.",
    )
    url_google_maps = models.URLField(
        "enlace para abrir en Google Maps",
        max_length=500,
        blank=True,
        validators=[validar_enlace_google_maps],
        help_text=(
            "En Google Maps: Compartir > Copiar enlace. Lo usa el botón «Abrir en Google Maps»; "
            "si lo dejas vacío, el botón busca la dirección del local."
        ),
    )

    class Meta:
        verbose_name = "configuración de la tienda"
        verbose_name_plural = "configuración de la tienda"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
        cache.delete(CLAVE_CACHE_CONFIGURACION)
        transaction.on_commit(lambda: cache.delete(CLAVE_CACHE_CONFIGURACION))
        revalidacion.revalidar_frontend(ETIQUETA_FRONTEND_CONFIGURACION)

    def delete(self, *args, **kwargs):
        raise ValidationError("La configuración de la tienda no se puede eliminar.")

    def __str__(self):
        return "Configuración de la tienda"


class CorrelativoPedido(models.Model):
    anio = models.PositiveSmallIntegerField("año", unique=True)
    ultimo_numero = models.PositiveIntegerField("último número", default=0)

    class Meta:
        verbose_name = "correlativo de pedidos"
        verbose_name_plural = "correlativos de pedidos"

    @classmethod
    def siguiente_codigo(cls, anio=None):
        anio = anio or timezone.localdate().year
        with transaction.atomic():
            correlativo, _ = cls.objects.select_for_update().get_or_create(anio=anio)
            correlativo.ultimo_numero = F("ultimo_numero") + 1
            correlativo.save(update_fields=["ultimo_numero"])
            correlativo.refresh_from_db(fields=["ultimo_numero"])
        return f"{PREFIJO_CODIGO}-{anio}-{correlativo.ultimo_numero:04d}"

    def __str__(self):
        return f"{self.anio}: {self.ultimo_numero}"


class MetodoEntrega(models.TextChoices):
    RECOJO_LOCAL = "recojo_local", "Recojo en el local"
    ENVIO_DOMICILIO = "envio_domicilio", "Envío a domicilio"


class EstadoPedido(models.TextChoices):
    PENDIENTE = "pendiente", "Pendiente"
    CONFIRMADO = "confirmado", "Confirmado"
    PAGADO = "pagado", "Pagado"
    LISTO_PARA_RECOJO = "listo_para_recojo", "Listo para recojo"
    ENVIADO = "enviado", "Enviado"
    ENTREGADO = "entregado", "Entregado"
    CANCELADO = "cancelado", "Cancelado"
    VENCIDO = "vencido", "Vencido"


CAMPOS_ENVIO = ("direccion", "distrito", "referencia")


def _monto(nombre):
    return models.DecimalField(nombre, max_digits=10, decimal_places=2, validators=[NO_NEGATIVO])


class Pedido(models.Model):
    codigo = models.CharField("código", max_length=20, unique=True, editable=False)
    token_acceso = models.UUIDField(
        "token de acceso", default=uuid.uuid4, unique=True, editable=False
    )
    usuario_id = models.PositiveBigIntegerField("id de usuario", null=True, blank=True)

    nombre_completo = models.CharField("nombre completo", max_length=150)
    telefono = models.CharField("teléfono", max_length=9, validators=[validar_telefono])
    email = models.EmailField("correo electrónico", blank=True)
    notas = models.TextField("notas", max_length=500, blank=True)

    metodo_entrega = models.CharField(
        "método de entrega", max_length=20, choices=MetodoEntrega.choices
    )
    direccion = models.CharField("dirección", max_length=255, blank=True)
    distrito = models.CharField("distrito", max_length=100, blank=True)
    referencia = models.CharField("referencia", max_length=255, blank=True)

    subtotal = _monto("subtotal")
    costo_envio = _monto("costo de envío")
    total = _monto("total")

    estado = models.CharField(
        "estado", max_length=20, choices=EstadoPedido.choices, default=EstadoPedido.PENDIENTE
    )
    expira_en = models.DateTimeField(
        "expira en", null=True, blank=True, help_text="Solo aplica a pedidos pendientes."
    )
    motivo_cancelacion = models.CharField("motivo de cancelación", max_length=255, blank=True)
    fecha_creacion = models.DateTimeField("fecha de creación", auto_now_add=True)
    fecha_actualizacion = models.DateTimeField("fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "pedido"
        verbose_name_plural = "pedidos"
        ordering = ["-fecha_creacion", "-id"]
        indexes = [
            models.Index(fields=["usuario_id", "-fecha_creacion"], name="pedido_usuario_fecha"),
            models.Index(fields=["telefono", "estado"], name="pedido_telefono_estado"),
            models.Index(fields=["estado", "expira_en"], name="pedido_estado_expira"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=Q(total=F("subtotal") + F("costo_envio")),
                name="pedido_total_cuadra",
                violation_error_message="El total debe ser el subtotal más el costo de envío.",
            ),
            models.CheckConstraint(
                condition=Q(metodo_entrega=MetodoEntrega.RECOJO_LOCAL, costo_envio=0)
                | Q(metodo_entrega=MetodoEntrega.ENVIO_DOMICILIO),
                name="pedido_recojo_sin_costo_envio",
                violation_error_message="El recojo en el local no tiene costo de envío.",
            ),
            models.CheckConstraint(
                condition=Q(metodo_entrega=MetodoEntrega.RECOJO_LOCAL)
                | (~Q(direccion="") & ~Q(distrito="") & ~Q(referencia="")),
                name="pedido_envio_con_direccion",
                violation_error_message="El envío a domicilio necesita dirección, distrito y referencia.",
            ),
        ]

    def clean(self):
        super().clean()
        if self.metodo_entrega == MetodoEntrega.ENVIO_DOMICILIO:
            faltantes = {
                campo: "Obligatorio para el envío a domicilio."
                for campo in CAMPOS_ENVIO
                if not getattr(self, campo).strip()
            }
            if faltantes:
                raise ValidationError(faltantes)

    def save(self, *args, **kwargs):
        if not self.codigo:
            with transaction.atomic():
                self.codigo = CorrelativoPedido.siguiente_codigo()
                super().save(*args, **kwargs)
            return
        super().save(*args, **kwargs)

    def __str__(self):
        return self.codigo


class LineaPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido, on_delete=models.CASCADE, related_name="lineas", verbose_name="pedido"
    )
    variante_id = models.PositiveBigIntegerField("id de variante", db_index=True)
    nombre_producto = models.CharField("producto", max_length=150)
    nombre_variante = models.CharField("tamaño", max_length=50)
    sku = models.CharField("SKU", max_length=64)
    imagen_url = models.URLField("imagen", max_length=500, blank=True)
    precio_unitario = models.DecimalField(
        "precio unitario",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    cantidad = models.PositiveSmallIntegerField("cantidad", validators=[MinValueValidator(1)])
    subtotal = _monto("subtotal")

    class Meta:
        verbose_name = "línea del pedido"
        verbose_name_plural = "líneas del pedido"
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "variante_id"],
                name="linea_pedido_variante_unica",
                violation_error_message="Esa variante ya está en el pedido.",
            ),
            models.CheckConstraint(
                condition=Q(cantidad__gte=1),
                name="linea_pedido_cantidad_positiva",
                violation_error_message="La cantidad debe ser al menos 1.",
            ),
            models.CheckConstraint(
                condition=Q(subtotal=F("precio_unitario") * F("cantidad")),
                name="linea_pedido_subtotal_cuadra",
                violation_error_message="El subtotal debe ser el precio unitario por la cantidad.",
            ),
        ]

    def __str__(self):
        return f"{self.cantidad} × {self.nombre_producto} ({self.nombre_variante})"


class HistorialEstadoPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido, on_delete=models.CASCADE, related_name="historial", verbose_name="pedido"
    )
    estado_anterior = models.CharField(
        "estado anterior", max_length=20, choices=EstadoPedido.choices, blank=True
    )
    estado_nuevo = models.CharField("estado nuevo", max_length=20, choices=EstadoPedido.choices)
    usuario_id = models.PositiveBigIntegerField("cambiado por", null=True, blank=True)
    comentario = models.CharField("comentario", max_length=255, blank=True)
    fecha = models.DateTimeField("fecha", auto_now_add=True)

    class Meta:
        verbose_name = "cambio de estado del pedido"
        verbose_name_plural = "historial de estados del pedido"
        ordering = ["fecha", "id"]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValidationError("El historial de un pedido no se puede modificar.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("El historial de un pedido no se puede eliminar.")

    def __str__(self):
        anterior = self.get_estado_anterior_display() or "—"
        return f"{self.pedido_id}: {anterior} → {self.get_estado_nuevo_display()}"
