from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.utils.text import slugify

from apps.catalogo.campos import CampoImagenCloudinary


def generar_slug_unico(instancia, texto):
    base = slugify(texto)[: instancia._meta.get_field("slug").max_length - 10] or "item"
    otros = type(instancia).objects.exclude(pk=instancia.pk)
    slug, sufijo = base, 2
    while otros.filter(slug=slug).exists():
        slug = f"{base}-{sufijo}"
        sufijo += 1
    return slug


class Categoria(models.Model):
    nombre = models.CharField("nombre", max_length=100, unique=True)
    slug = models.SlugField("slug", max_length=120, unique=True, blank=True)
    descripcion = models.TextField("descripción", blank=True)
    imagen = CampoImagenCloudinary("imagen", folder="belenes-joshua/categorias", blank=True)
    orden = models.PositiveSmallIntegerField("orden", default=0)
    es_destacada = models.BooleanField("destacada en Inicio", default=False)
    activa = models.BooleanField("activa", default=True)

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["orden", "nombre"]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generar_slug_unico(self, self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField("nombre", max_length=150)
    slug = models.SlugField("slug", max_length=170, unique=True, blank=True)
    descripcion = models.TextField("descripción", blank=True)
    descripcion_corta = models.CharField("descripción corta", max_length=200, blank=True)
    precio = models.DecimalField(
        "precio",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    precio_anterior = models.DecimalField(
        "precio anterior",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Precio tachado. Debe ser mayor que el precio actual.",
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name="productos",
        verbose_name="categoría",
    )
    es_destacado = models.BooleanField("destacado en Inicio", default=False)
    activo = models.BooleanField("activo", default=True)
    disponible_desde = models.DateField(
        "disponible desde", null=True, blank=True, help_text="Vacío: sin fecha de inicio."
    )
    disponible_hasta = models.DateField(
        "disponible hasta", null=True, blank=True, help_text="Vacío: sin fecha de fin."
    )
    fecha_creacion = models.DateTimeField("fecha de creación", auto_now_add=True)
    fecha_actualizacion = models.DateTimeField("fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "producto"
        verbose_name_plural = "productos"
        ordering = ["-fecha_creacion"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(precio__gt=0),
                name="producto_precio_positivo",
                violation_error_message="El precio debe ser mayor que cero.",
            ),
            models.CheckConstraint(
                condition=models.Q(precio_anterior__isnull=True)
                | models.Q(precio_anterior__gt=models.F("precio")),
                name="producto_precio_anterior_mayor",
                violation_error_message="El precio anterior debe ser mayor que el precio actual.",
            ),
            models.CheckConstraint(
                condition=models.Q(disponible_desde__isnull=True)
                | models.Q(disponible_hasta__isnull=True)
                | models.Q(disponible_desde__lte=models.F("disponible_hasta")),
                name="producto_temporada_valida",
                violation_error_message="La fecha de inicio debe ser anterior a la fecha de fin.",
            ),
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generar_slug_unico(self, self.nombre)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class ImagenProducto(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name="imagenes",
        verbose_name="producto",
    )
    imagen = CampoImagenCloudinary("imagen", folder="belenes-joshua/productos")
    texto_alternativo = models.CharField(
        "texto alternativo",
        max_length=255,
        help_text="Describe la imagen para lectores de pantalla.",
    )
    orden = models.PositiveSmallIntegerField("orden", default=0)
    es_principal = models.BooleanField("principal", default=False)

    class Meta:
        verbose_name = "imagen de producto"
        verbose_name_plural = "imágenes de producto"
        ordering = ["-es_principal", "orden", "id"]

    # Sin UniqueConstraint condicional: en el admin impediría cambiar la principal en un solo
    # guardado. La unicidad se mantiene desmarcando las demás al guardar.
    def save(self, *args, **kwargs):
        with transaction.atomic():
            if self.es_principal:
                ImagenProducto.objects.filter(
                    producto_id=self.producto_id, es_principal=True
                ).exclude(pk=self.pk).update(es_principal=False)
            super().save(*args, **kwargs)

    def __str__(self):
        return self.texto_alternativo
