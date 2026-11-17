from django.contrib.auth.management import create_permissions
from django.db import migrations

from apps.usuarios import roles


def crear_roles(apps, schema_editor):
    # En una base nueva los permisos aún no existen: se crean al terminar migrate.
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    roles.sincronizar_roles(apps.get_model("auth", "Group"), apps.get_model("auth", "Permission"))


def borrar_roles(apps, schema_editor):
    apps.get_model("auth", "Group").objects.filter(name__in=roles.PERMISOS).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("usuarios", "0001_initial"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
        ("catalogo", "0005_quitar_precio_de_producto"),
        ("inventario", "0001_stock_movimientos_y_reservas"),
    ]

    operations = [
        migrations.RunPython(crear_roles, borrar_roles),
    ]
