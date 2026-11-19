from django.core.management.base import BaseCommand

from apps.facturacion import services


class Command(BaseCommand):
    help = "Marca como vencidos los pedidos pendientes cuya reserva expiró y libera su stock."

    def add_arguments(self, parser):
        parser.add_argument(
            "--simular",
            action="store_true",
            help="Muestra qué pedidos se vencerían sin cambiar nada.",
        )

    def handle(self, *args, **options):
        simular = options["simular"]
        resultado = services.vencer_pedidos(simular=simular)
        detalle = f": {', '.join(resultado.codigos)}" if resultado.codigos else ""
        if simular:
            self.stdout.write(
                f"[Simulación] Pedidos que se vencerían: {resultado.cantidad}{detalle}."
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f"Pedidos vencidos: {resultado.cantidad}{detalle}.")
            )
