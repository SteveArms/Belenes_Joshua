from django.db import migrations, models

import apps.catalogo.campos


def copiar_imagen_principal(apps, schema_editor):
    Producto = apps.get_model("catalogo", "Producto")
    ImagenProducto = apps.get_model("catalogo", "ImagenProducto")
    vistos = set()
    for imagen in ImagenProducto.objects.order_by("producto_id", "-es_principal", "orden", "id"):
        if imagen.producto_id in vistos:
            continue
        vistos.add(imagen.producto_id)
        Producto.objects.filter(pk=imagen.producto_id).update(
            imagen=imagen.imagen, texto_alternativo=imagen.texto_alternativo
        )


def restaurar_imagen(apps, schema_editor):
    Producto = apps.get_model("catalogo", "Producto")
    ImagenProducto = apps.get_model("catalogo", "ImagenProducto")
    ImagenProducto.objects.bulk_create(
        ImagenProducto(
            producto=producto,
            imagen=producto.imagen,
            texto_alternativo=producto.texto_alternativo,
            orden=0,
            es_principal=True,
        )
        for producto in Producto.objects.exclude(imagen="")
    )


class Migration(migrations.Migration):
    dependencies = [
        ("catalogo", "0005_quitar_precio_de_producto"),
    ]

    operations = [
        migrations.AddField(
            model_name="producto",
            name="imagen",
            field=apps.catalogo.campos.CampoImagenCloudinary(
                blank=True, max_length=255, verbose_name="imagen"
            ),
        ),
        migrations.AddField(
            model_name="producto",
            name="texto_alternativo",
            field=models.CharField(
                blank=True,
                help_text="Describe la imagen para lectores de pantalla.",
                max_length=255,
                verbose_name="texto alternativo",
            ),
        ),
        migrations.RunPython(copiar_imagen_principal, restaurar_imagen),
        migrations.DeleteModel(
            name="ImagenProducto",
        ),
    ]
