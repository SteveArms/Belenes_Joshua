from django.core.management.base import BaseCommand, CommandError

from apps.usuarios import services
from apps.usuarios.exceptions import RolInvalido, UsuarioNoEncontrado


class Command(BaseCommand):
    help = (
        "Asigna un rol de la tienda a un usuario y lo marca como staff para que entre al admin. "
        "Roles: administrador, inventario, catalogo o pedidos (también el nombre completo entre comillas)."
    )

    def add_arguments(self, parser):
        parser.add_argument("email")
        parser.add_argument("rol")

    def handle(self, *args, **options):
        try:
            rol = services.asignar_rol(options["email"], options["rol"])
        except (RolInvalido, UsuarioNoEncontrado) as error:
            raise CommandError(str(error)) from error
        self.stdout.write(self.style.SUCCESS(f"{options['email']} ahora tiene el rol {rol}."))
