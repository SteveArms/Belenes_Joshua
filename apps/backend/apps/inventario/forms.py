from django import forms

from apps.catalogo import services as catalogo
from apps.inventario.models import Stock, TipoMovimiento

TIPOS_MANUALES = [
    (tipo.value, tipo.label)
    for tipo in (
        TipoMovimiento.ENTRADA,
        TipoMovimiento.AJUSTE_POSITIVO,
        TipoMovimiento.AJUSTE_NEGATIVO,
    )
]


class StockForm(forms.ModelForm):
    class Meta:
        model = Stock
        fields = ("variante_id", "umbral_stock_bajo")
        help_texts = {"variante_id": "Id de la variante del catálogo (cada tamaño tiene el suyo)."}

    def clean_variante_id(self):
        variante_id = self.cleaned_data["variante_id"]
        if variante_id not in catalogo.obtener_variantes_por_ids([variante_id]):
            raise forms.ValidationError("No existe una variante con ese id en el catálogo.")
        return variante_id


class MovimientoStockForm(forms.Form):
    tipo = forms.ChoiceField(label="Tipo de movimiento", choices=TIPOS_MANUALES)
    cantidad = forms.IntegerField(
        label="Cantidad",
        min_value=1,
        error_messages={"min_value": "Escribe una cantidad de 1 o más unidades."},
    )
    motivo = forms.CharField(
        label="Motivo",
        max_length=255,
        help_text="Por ejemplo: compra al taller, conteo físico o pieza dañada.",
        error_messages={"required": "Escribe el motivo del movimiento."},
    )
