from django.core.management.base import BaseCommand

from apps.carrito import services


class Command(BaseCommand):
    help = (
        f"Marca como abandonados los carritos de invitado sin actividad en "
        f"{services.DIAS_PARA_ABANDONAR} días y borra los que llevan más de "
        f"{services.DIAS_PARA_BORRAR}."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--simular",
            action="store_true",
            help="Muestra cuántos carritos se marcarían y borrarían sin cambiar nada.",
        )

    def handle(self, *args, **options):
        simular = options["simular"]
        resultado = services.limpiar_carritos_abandonados(simular=simular)
        verbos = ("se marcarían", "se borrarían") if simular else ("marcados", "borrados")
        mensaje = (
            f"Carritos de invitado {verbos[0]} como abandonados: "
            f"{resultado.marcados_abandonados}. {verbos[1].capitalize()}: {resultado.borrados}."
        )
        if simular:
            self.stdout.write(f"[Simulación] {mensaje}")
        else:
            self.stdout.write(self.style.SUCCESS(mensaje))
