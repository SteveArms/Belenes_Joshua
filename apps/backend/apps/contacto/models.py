from django.core.validators import MaxLengthValidator, RegexValidator
from django.db import models

MAX_MENSAJE = 2000

validar_telefono = RegexValidator(r"^9\d{8}$", "El teléfono debe tener 9 dígitos y empezar con 9.")


class AsuntoMensaje(models.TextChoices):
    CONSULTA_PRODUCTO = "consulta_producto", "Consulta sobre un producto"
    PEDIDO = "pedido", "Sobre un pedido"
    ENVIOS = "envios", "Envíos y entregas"
    OTRO = "otro", "Otro"


class EstadoMensaje(models.TextChoices):
    NUEVO = "nuevo", "Nuevo"
    EN_ATENCION = "en_atencion", "En atención"
    RESPONDIDO = "respondido", "Respondido"
    ARCHIVADO = "archivado", "Archivado"


class MensajeContacto(models.Model):
    nombre = models.CharField("nombre", max_length=120)
    email = models.EmailField("email")
    telefono = models.CharField("teléfono", max_length=9, blank=True, validators=[validar_telefono])
    asunto = models.CharField("asunto", max_length=20, choices=AsuntoMensaje.choices)
    mensaje = models.TextField(
        "mensaje", max_length=MAX_MENSAJE, validators=[MaxLengthValidator(MAX_MENSAJE)]
    )
    usuario_id = models.PositiveBigIntegerField("usuario", null=True, blank=True, db_index=True)
    estado = models.CharField(
        "estado",
        max_length=20,
        choices=EstadoMensaje.choices,
        default=EstadoMensaje.NUEVO,
        db_index=True,
    )
    nota_interna = models.TextField("nota interna", blank=True)
    atendido_por_id = models.PositiveBigIntegerField("atendido por", null=True, blank=True)
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    fecha_creacion = models.DateTimeField("recibido", auto_now_add=True, db_index=True)
    fecha_actualizacion = models.DateTimeField("actualizado", auto_now=True)

    class Meta:
        verbose_name = "mensaje de contacto"
        verbose_name_plural = "mensajes de contacto"
        ordering = ("-fecha_creacion", "-pk")

    def __str__(self):
        return f"{self.nombre} · {self.get_asunto_display()}"
