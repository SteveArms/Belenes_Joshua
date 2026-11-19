from decimal import Decimal

from django.db import migrations


def crear_configuracion(apps, schema_editor):
    ConfiguracionTienda = apps.get_model("facturacion", "ConfiguracionTienda")
    ConfiguracionTienda.objects.get_or_create(
        pk=1,
        defaults={
            "costo_envio_domicilio": Decimal("20.00"),
            "horas_reserva": 48,
            "max_pedidos_pendientes_por_telefono": 3,
        },
    )


def borrar_configuracion(apps, schema_editor):
    apps.get_model("facturacion", "ConfiguracionTienda").objects.filter(pk=1).delete()


class Migration(migrations.Migration):
    dependencies = [("facturacion", "0001_pedidos_y_configuracion")]

    operations = [migrations.RunPython(crear_configuracion, borrar_configuracion)]
