from django.contrib.auth.management import create_permissions
from django.db import migrations

from apps.usuarios import roles


def sincronizar(apps, schema_editor):
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    roles.sincronizar_roles(apps.get_model("auth", "Group"), apps.get_model("auth", "Permission"))


def borrar_rol(apps, schema_editor):
    apps.get_model("auth", "Group").objects.filter(name=roles.ENCARGADO_PEDIDOS).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("usuarios", "0003_roles_carrito"),
        ("facturacion", "0002_configuracion_inicial"),
    ]

    operations = [
        migrations.RunPython(sincronizar, borrar_rol),
    ]
