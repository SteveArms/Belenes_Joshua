from django import forms

from apps.catalogo import services as catalogo
from apps.inventario.models import Stock

ENTRADA = "entrada"
AJUSTE = "ajuste"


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
    tipo = forms.ChoiceField(
        label="Tipo de movimiento",
        choices=[(ENTRADA, "Entrada de mercadería"), (AJUSTE, "Ajuste por conteo")],
    )
    cantidad = forms.IntegerField(
        label="Cantidad",
        min_value=0,
        help_text="En una entrada, las unidades que llegan. En un ajuste, la cantidad "
        "disponible real después de contar.",
        error_messages={"min_value": "Escribe una cantidad de 0 o más unidades."},
    )
    motivo = forms.CharField(
        label="Motivo",
        max_length=255,
        help_text="Por ejemplo: compra al taller, conteo físico o pieza dañada.",
        error_messages={"required": "Escribe el motivo del movimiento."},
    )

    def clean(self):
        datos = super().clean()
        if datos.get("tipo") == ENTRADA and datos.get("cantidad") == 0:
            self.add_error("cantidad", "Una entrada debe sumar al menos 1 unidad.")
        return datos
