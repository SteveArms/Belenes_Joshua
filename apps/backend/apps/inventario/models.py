from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class EstadoStock(models.TextChoices):
    AGOTADO = "agotado", "Agotado"
    STOCK_BAJO = "stock_bajo", "Stock bajo"
    OK = "ok", "OK"


class Stock(models.Model):
    # Id de catalogo.VarianteProducto: sin ForeignKey entre módulos.
    variante_id = models.PositiveBigIntegerField("variante", unique=True)
    cantidad_disponible = models.PositiveIntegerField("disponible", default=0)
    cantidad_reservada = models.PositiveIntegerField("reservado", default=0)
    umbral_stock_bajo = models.PositiveIntegerField("umbral de stock bajo", default=3)
    fecha_actualizacion = models.DateTimeField("fecha de actualización", auto_now=True)

    class Meta:
        verbose_name = "stock"
        verbose_name_plural = "stock"
        ordering = ["variante_id"]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad_disponible__gte=0),
                name="stock_disponible_no_negativo",
                violation_error_message="La cantidad disponible no puede ser negativa.",
            ),
            models.CheckConstraint(
                condition=Q(cantidad_reservada__gte=0),
                name="stock_reservado_no_negativo",
                violation_error_message="La cantidad reservada no puede ser negativa.",
            ),
            models.CheckConstraint(
                condition=Q(cantidad_reservada__lte=F("cantidad_disponible")),
                name="stock_reservado_no_supera_disponible",
                violation_error_message="No se puede reservar más de lo disponible.",
            ),
        ]

    @property
    def cantidad_vendible(self):
        return self.cantidad_disponible - self.cantidad_reservada

    @property
    def esta_agotado(self):
        return self.cantidad_vendible <= 0

    @property
    def stock_bajo(self):
        return 0 < self.cantidad_vendible <= self.umbral_stock_bajo

    @property
    def estado(self):
        if self.esta_agotado:
            return EstadoStock.AGOTADO
        if self.stock_bajo:
            return EstadoStock.STOCK_BAJO
        return EstadoStock.OK

    def __str__(self):
        return f"Stock de la variante {self.variante_id}"


class TipoMovimiento(models.TextChoices):
    ENTRADA = "entrada", "Entrada"
    VENTA = "venta", "Venta"
    AJUSTE_POSITIVO = "ajuste_positivo", "Ajuste positivo"
    AJUSTE_NEGATIVO = "ajuste_negativo", "Ajuste negativo"
    RESERVA = "reserva", "Reserva"
    LIBERACION_RESERVA = "liberacion_reserva", "Liberación de reserva"
    DEVOLUCION = "devolucion", "Devolución"


class MovimientoInventario(models.Model):
    variante_id = models.PositiveBigIntegerField("variante", db_index=True)
    tipo = models.CharField("tipo", max_length=20, choices=TipoMovimiento.choices)
    cantidad = models.PositiveIntegerField("cantidad")
    stock_resultante = models.PositiveIntegerField(
        "stock resultante", help_text="Cantidad disponible después del movimiento."
    )
    motivo = models.CharField("motivo", max_length=255, blank=True)
    referencia = models.CharField(
        "referencia", max_length=100, blank=True, db_index=True, help_text="Ej.: número de pedido."
    )
    usuario_id = models.PositiveBigIntegerField("usuario", null=True, blank=True, db_index=True)
    fecha = models.DateTimeField("fecha", auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "movimiento de inventario"
        verbose_name_plural = "movimientos de inventario"
        ordering = ["-fecha", "-id"]
        indexes = [models.Index(fields=["variante_id", "-fecha"], name="movimiento_variante_fecha")]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="movimiento_cantidad_positiva",
                violation_error_message="La cantidad debe ser mayor que cero.",
            ),
        ]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValidationError("Un movimiento de inventario no se puede modificar.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Un movimiento de inventario no se puede eliminar.")

    def __str__(self):
        return f"{self.get_tipo_display()} de {self.cantidad} (variante {self.variante_id})"


class EstadoReserva(models.TextChoices):
    ACTIVA = "activa", "Activa"
    CONFIRMADA = "confirmada", "Confirmada"
    LIBERADA = "liberada", "Liberada"
    VENCIDA = "vencida", "Vencida"


class ReservaStock(models.Model):
    variante_id = models.PositiveBigIntegerField("variante", db_index=True)
    cantidad = models.PositiveIntegerField("cantidad")
    referencia = models.CharField(
        "referencia", max_length=100, db_index=True, help_text="Identifica el checkout."
    )
    estado = models.CharField(
        "estado", max_length=20, choices=EstadoReserva.choices, default=EstadoReserva.ACTIVA
    )
    expira_en = models.DateTimeField("expira en")
    fecha_creacion = models.DateTimeField("fecha de creación", auto_now_add=True)

    class Meta:
        verbose_name = "reserva de stock"
        verbose_name_plural = "reservas de stock"
        ordering = ["-fecha_creacion", "-id"]
        indexes = [models.Index(fields=["estado", "expira_en"], name="reserva_estado_expiracion")]
        constraints = [
            models.CheckConstraint(
                condition=Q(cantidad__gt=0),
                name="reserva_cantidad_positiva",
                violation_error_message="La cantidad debe ser mayor que cero.",
            ),
            models.UniqueConstraint(
                fields=["referencia", "variante_id"],
                condition=Q(estado=EstadoReserva.ACTIVA),
                name="reserva_activa_unica_por_referencia",
                violation_error_message="Ya hay una reserva activa de esta variante para este checkout.",
            ),
        ]

    def __str__(self):
        return f"Reserva {self.referencia} · variante {self.variante_id}"
