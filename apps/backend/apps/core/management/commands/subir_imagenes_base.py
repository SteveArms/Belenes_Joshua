from collections import Counter

from django.core.management.base import BaseCommand, CommandError

from apps.core import services

ETIQUETAS = {
    services.SUBIDA: ("Subida", "Se subiría"),
    services.OMITIDA: ("Omitida", "Se omitiría"),
    services.FALLIDA: ("Fallida", "Fallaría"),
}


class Command(BaseCommand):
    help = (
        "Sube a Cloudinary (belenes-joshua/base/) las imágenes jpg, jpeg, png o webp de hasta "
        "5 MB de una carpeta y las registra en datos/imagenes_base.json. No sobrescribe las "
        "que ya existen."
    )

    def add_arguments(self, parser):
        parser.add_argument("carpeta", help="Carpeta con las imágenes a subir.")
        parser.add_argument(
            "--simular",
            action="store_true",
            help="Muestra qué haría sin subir nada ni escribir el registro.",
        )

    def handle(self, *args, **options):
        simular = options["simular"]
        try:
            resultados = services.subir_imagenes_base(options["carpeta"], simular=simular)
        except NotADirectoryError as error:
            raise CommandError(str(error)) from error

        if not resultados:
            self.stdout.write("La carpeta no tiene archivos.")
            return

        for resultado in resultados:
            etiqueta = ETIQUETAS[resultado.estado][1 if simular else 0]
            linea = f"{etiqueta}: {resultado.nombre} -> {resultado.public_id}"
            if resultado.detalle:
                linea += f" ({resultado.detalle})"
            estilo = (
                self.style.ERROR if resultado.estado == services.FALLIDA else self.style.SUCCESS
            )
            self.stdout.write(estilo(linea) if resultado.estado != services.OMITIDA else linea)

        if not simular:
            ruta = services.guardar_registro(resultados)
            self.stdout.write(f"Registro actualizado: {ruta}")

        totales = Counter(resultado.estado for resultado in resultados)
        prefijo = "Simulación. " if simular else ""
        self.stdout.write(
            f"{prefijo}Subidas: {totales[services.SUBIDA]}, "
            f"omitidas: {totales[services.OMITIDA]}, fallidas: {totales[services.FALLIDA]}."
        )
        if totales[services.FALLIDA] and not simular:
            raise CommandError("Algunas imágenes no se pudieron subir.")
