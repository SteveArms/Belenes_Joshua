from django.core.serializers.json import DjangoJSONEncoder
from django.db import models


class RegistroAuditoria(models.Model):
    usuario_id = models.PositiveBigIntegerField("usuario", null=True, blank=True, db_index=True)
    accion = models.CharField("acción", max_length=50, db_index=True)
    modulo = models.CharField("módulo", max_length=50, db_index=True)
    objeto_tipo = models.CharField("tipo de objeto", max_length=50, blank=True)
    objeto_id = models.CharField("id del objeto", max_length=64, blank=True)
    descripcion = models.CharField("descripción", max_length=255, blank=True)
    datos_antes = models.JSONField("datos antes", null=True, blank=True, encoder=DjangoJSONEncoder)
    datos_despues = models.JSONField(
        "datos después", null=True, blank=True, encoder=DjangoJSONEncoder
    )
    ip = models.GenericIPAddressField("IP", null=True, blank=True)
    fecha = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "registro de auditoría"
        verbose_name_plural = "registros de auditoría"
        ordering = ("-fecha", "-pk")
        indexes = [models.Index(fields=("objeto_tipo", "objeto_id"))]

    def __str__(self):
        return f"{self.modulo}.{self.accion} ({self.fecha:%Y-%m-%d %H:%M})"
