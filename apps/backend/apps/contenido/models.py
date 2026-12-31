from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q

from apps.core import revalidacion
from apps.core.campos import CampoImagenCloudinary

ETIQUETA_FRONTEND_NOSOTROS = "nosotros"
CARPETA_IMAGENES = "belenes-joshua/nosotros"
FALTA_TEXTO_ALTERNATIVO = "Describe la imagen para quien no puede verla."

# Nombres de lucide-react que el frontend sabe dibujar.
ICONOS = [
    ("Award", "Medalla"),
    ("Brush", "Brocha"),
    ("Droplets", "Gotas"),
    ("Feather", "Pluma"),
    ("Gem", "Gema"),
    ("Grid3x3", "Cuadrícula"),
    ("Hammer", "Martillo"),
    ("Hand", "Mano"),
    ("HandHeart", "Mano con corazón"),
    ("Heart", "Corazón"),
    ("House", "Casa"),
    ("Leaf", "Hoja"),
    ("MapPin", "Ubicación"),
    ("Package", "Paquete"),
    ("Palette", "Paleta de pintura"),
    ("Ruler", "Regla"),
    ("ShieldCheck", "Escudo"),
    ("Sparkles", "Destellos"),
    ("Star", "Estrella"),
    ("TreePine", "Pino"),
    ("Truck", "Camión"),
    ("Users", "Personas"),
]


class ContenidoNosotros(models.Model):
    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        revalidacion.revalidar_frontend(ETIQUETA_FRONTEND_NOSOTROS)

    def delete(self, *args, **kwargs):
        resultado = super().delete(*args, **kwargs)
        revalidacion.revalidar_frontend(ETIQUETA_FRONTEND_NOSOTROS)
        return resultado


class ElementoOrdenado(ContenidoNosotros):
    orden = models.PositiveSmallIntegerField("orden", default=0)
    activo = models.BooleanField("activo", default=True)

    class Meta:
        abstract = True
        ordering = ["orden", "id"]


class ConImagen(models.Model):
    imagen = CampoImagenCloudinary("imagen", folder=CARPETA_IMAGENES, blank=True)
    texto_alternativo = models.CharField(
        "texto alternativo",
        max_length=200,
        blank=True,
        help_text="Obligatorio si hay imagen. La describe para lectores de pantalla.",
    )

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if self.imagen and not self.texto_alternativo.strip():
            raise ValidationError({"texto_alternativo": FALTA_TEXTO_ALTERNATIVO})


class PaginaNosotros(ContenidoNosotros):
    antetitulo = models.CharField("antetítulo", max_length=100, blank=True)
    titulo = models.CharField("título", max_length=150)
    subtitulo = models.TextField("subtítulo", max_length=400, blank=True)
    imagen_portada = CampoImagenCloudinary("imagen de portada", folder=CARPETA_IMAGENES, blank=True)
    texto_alternativo_portada = models.CharField(
        "texto alternativo de la portada",
        max_length=200,
        blank=True,
        help_text="Obligatorio si hay imagen. La describe para lectores de pantalla.",
    )
    cita_destacada = models.TextField("cita destacada", max_length=300, blank=True)
    autor_cita = models.CharField("autor de la cita", max_length=100, blank=True)

    antetitulo_historia = models.CharField("antetítulo", max_length=100, blank=True)
    titulo_historia = models.CharField("título", max_length=150, blank=True)
    subtitulo_historia = models.CharField("subtítulo", max_length=150, blank=True)
    texto_historia = models.TextField(
        "texto", blank=True, help_text="Deja una línea en blanco para separar párrafos."
    )

    antetitulo_proceso = models.CharField("antetítulo", max_length=100, blank=True)
    titulo_proceso = models.CharField("título", max_length=150, blank=True)
    descripcion_proceso = models.TextField("descripción", max_length=400, blank=True)

    antetitulo_valores = models.CharField("antetítulo", max_length=100, blank=True)
    titulo_valores = models.CharField("título", max_length=150, blank=True)
    mision = models.TextField("misión", blank=True)
    vision = models.TextField("visión", blank=True)
    titulo_compromiso = models.CharField("título del compromiso", max_length=150, blank=True)
    texto_compromiso = models.TextField("texto del compromiso", max_length=400, blank=True)

    antetitulo_equipo = models.CharField("antetítulo", max_length=100, blank=True)
    titulo_equipo = models.CharField("título", max_length=150, blank=True)
    descripcion_equipo = models.TextField("descripción", max_length=400, blank=True)

    antetitulo_llamada_accion = models.CharField("antetítulo", max_length=100, blank=True)
    titulo_llamada_accion = models.CharField("título", max_length=150, blank=True)
    texto_llamada_accion = models.TextField("texto", max_length=500, blank=True)
    puntos_llamada_accion = models.TextField(
        "puntos destacados", max_length=400, blank=True, help_text="Uno por línea."
    )

    fecha_actualizacion = models.DateTimeField("última actualización", auto_now=True)

    class Meta:
        verbose_name = "página Nosotros"
        verbose_name_plural = "página Nosotros"

    def clean(self):
        super().clean()
        if self.imagen_portada and not self.texto_alternativo_portada.strip():
            raise ValidationError({"texto_alternativo_portada": FALTA_TEXTO_ALTERNATIVO})

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("La página Nosotros no se puede eliminar.")

    def __str__(self):
        return "Página Nosotros"


class ValorMarca(ElementoOrdenado):
    titulo = models.CharField("título", max_length=100)
    descripcion = models.TextField("descripción", max_length=400)
    icono = models.CharField("ícono", max_length=30, choices=ICONOS, blank=True)

    class Meta(ElementoOrdenado.Meta):
        verbose_name = "valor de la marca"
        verbose_name_plural = "valores de la marca"

    def __str__(self):
        return self.titulo


class PasoProceso(ConImagen, ElementoOrdenado):
    antetitulo = models.CharField("antetítulo", max_length=60, blank=True)
    titulo = models.CharField("título", max_length=100)
    descripcion = models.TextField("descripción", max_length=400)

    class Meta(ElementoOrdenado.Meta):
        verbose_name = "paso del proceso"
        verbose_name_plural = "pasos del proceso"

    def __str__(self):
        return self.titulo


class MaterialTecnica(ConImagen, ElementoOrdenado):
    antetitulo = models.CharField("antetítulo", max_length=60, blank=True)
    titulo = models.CharField("título", max_length=100)
    descripcion = models.TextField("descripción", max_length=400)
    icono = models.CharField("ícono", max_length=30, choices=ICONOS, blank=True)

    class Meta(ElementoOrdenado.Meta):
        verbose_name = "material o técnica"
        verbose_name_plural = "materiales y técnicas"

    def __str__(self):
        return self.titulo


class UbicacionCifra(models.TextChoices):
    HISTORIA = "historia", "Datos de la historia"
    FRANJA = "franja", "Franja de cifras"
    FUNDADOR = "fundador", "Datos de la persona destacada"


class Cifra(ElementoOrdenado):
    ubicacion = models.CharField(
        "ubicación", max_length=10, choices=UbicacionCifra.choices, default=UbicacionCifra.FRANJA
    )
    valor = models.CharField("valor", max_length=40, help_text="Ej.: +500, 100%, Arequipa.")
    etiqueta = models.CharField("etiqueta", max_length=60)
    descripcion = models.CharField("descripción", max_length=200, blank=True)

    class Meta(ElementoOrdenado.Meta):
        verbose_name = "cifra"
        verbose_name_plural = "cifras"

    def __str__(self):
        return f"{self.valor} · {self.etiqueta}"


class MiembroEquipo(ConImagen, ElementoOrdenado):
    nombre = models.CharField("nombre", max_length=100)
    cargo = models.CharField("cargo", max_length=100)
    biografia = models.TextField("biografía", max_length=800, blank=True)
    cita = models.TextField("cita", max_length=300, blank=True)
    es_destacado = models.BooleanField(
        "destacado", default=False, help_text="Se muestra en grande. Solo puede haber uno."
    )

    class Meta(ElementoOrdenado.Meta):
        verbose_name = "miembro del equipo"
        verbose_name_plural = "miembros del equipo"
        constraints = [
            models.UniqueConstraint(
                fields=["es_destacado"],
                condition=Q(es_destacado=True),
                name="equipo_un_solo_destacado",
                violation_error_message="Ya hay otra persona destacada. Quítale la marca primero.",
            )
        ]

    def __str__(self):
        return self.nombre
