from django.core.management.base import BaseCommand

from apps.contenido import services


class Command(BaseCommand):
    help = "Crea el contenido inicial de la página Nosotros. No modifica lo que ya existe."

    def handle(self, *args, **options):
        creados = services.cargar_contenido_inicial()
        if not creados:
            self.stdout.write("La página Nosotros ya tiene contenido: no se cambió nada.")
            return
        detalle = ", ".join(f"{nombre}: {total}" for nombre, total in creados.items())
        self.stdout.write(self.style.SUCCESS(f"Contenido creado ({detalle})."))
