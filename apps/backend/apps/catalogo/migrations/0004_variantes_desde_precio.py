from django.db import migrations
from django.utils.text import slugify

NOMBRE_UNICO = "Único"


def _sku_libre(VarianteProducto, base, usados):
    sku, sufijo = base, 2
    while sku in usados or VarianteProducto.objects.filter(sku=sku).exists():
        sku = f"{base}-{sufijo}"
        sufijo += 1
    usados.add(sku)
    return sku


def crear_variantes_unicas(apps, schema_editor):
    Producto = apps.get_model("catalogo", "Producto")
    VarianteProducto = apps.get_model("catalogo", "VarianteProducto")
    usados = set()
    nuevas = []
    for producto in Producto.objects.filter(variantes__isnull=True).order_by("id"):
        base = slugify(f"{producto.slug} {NOMBRE_UNICO}").upper()[:54] or "SKU"
        nuevas.append(
            VarianteProducto(
                producto=producto,
                nombre=NOMBRE_UNICO,
                sku=_sku_libre(VarianteProducto, base, usados),
                precio=producto.precio,
                precio_anterior=producto.precio_anterior,
                orden=0,
                activa=True,
            )
        )
    VarianteProducto.objects.bulk_create(nuevas)


def restaurar_precios(apps, schema_editor):
    Producto = apps.get_model("catalogo", "Producto")
    VarianteProducto = apps.get_model("catalogo", "VarianteProducto")
    for producto in Producto.objects.all():
        variante = (
            VarianteProducto.objects.filter(producto=producto).order_by("precio", "id").first()
        )
        if variante:
            producto.precio = variante.precio
            producto.precio_anterior = variante.precio_anterior
            producto.save(update_fields=["precio", "precio_anterior"])


class Migration(migrations.Migration):
    dependencies = [
        ("catalogo", "0003_categorias_jerarquicas_y_variantes"),
    ]

    operations = [
        migrations.RunPython(crear_variantes_unicas, restaurar_precios),
    ]
