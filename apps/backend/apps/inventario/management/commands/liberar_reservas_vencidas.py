from django.core.management.base import BaseCommand

from apps.inventario import services


class Command(BaseCommand):
    help = "Marca como vencidas las reservas de stock expiradas y devuelve su stock."

    def handle(self, *args, **options):
        total = services.liberar_reservas_vencidas()
        self.stdout.write(self.style.SUCCESS(f"Reservas vencidas liberadas: {total}."))
