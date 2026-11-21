from django.contrib.auth.management import create_permissions
from django.db import migrations

from apps.usuarios import roles


def sincronizar(apps, schema_editor):
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    roles.sincronizar_roles(apps.get_model("auth", "Group"), apps.get_model("auth", "Permission"))


class Migration(migrations.Migration):
    dependencies = [
        ("usuarios", "0004_roles_pedidos"),
        ("auditoria", "0001_registro_auditoria"),
    ]

    operations = [
        migrations.RunPython(sincronizar, migrations.RunPython.noop),
    ]
