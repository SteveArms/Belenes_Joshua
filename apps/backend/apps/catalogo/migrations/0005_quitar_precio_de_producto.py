from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("catalogo", "0004_variantes_desde_precio"),
    ]

    operations = [
        migrations.RemoveConstraint(
            model_name="producto",
            name="producto_precio_positivo",
        ),
        migrations.RemoveConstraint(
            model_name="producto",
            name="producto_precio_anterior_mayor",
        ),
        migrations.RemoveField(
            model_name="producto",
            name="precio",
        ),
        migrations.RemoveField(
            model_name="producto",
            name="precio_anterior",
        ),
    ]
