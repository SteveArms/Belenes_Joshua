from django.contrib.auth.management import create_permissions
from django.db import migrations

from apps.usuarios import roles


def sincronizar(apps, schema_editor):
    apps.get_model("contenttypes", "ContentType").objects.filter(
        app_label="catalogo", model="imagenproducto"
    ).delete()
    for app_config in apps.get_app_configs():
        app_config.models_module = True
        create_permissions(app_config, apps=apps, verbosity=0)
        app_config.models_module = None
    roles.sincronizar_roles(apps.get_model("auth", "Group"), apps.get_model("auth", "Permission"))


class Migration(migrations.Migration):
    dependencies = [
        ("usuarios", "0006_roles_contacto"),
        ("catalogo", "0006_imagen_unica_en_producto"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [
        migrations.RunPython(sincronizar, migrations.RunPython.noop),
    ]
