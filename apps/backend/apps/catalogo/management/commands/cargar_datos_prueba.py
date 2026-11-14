from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.catalogo.models import Categoria, ImagenProducto, Producto
from apps.core.services import obtener_imagenes_base

DESCRIPCION_IMAGENES = {
    "belenes-joshua/base/hero-pesebre": (
        "pesebre artesanal con la Sagrada Familia iluminado con luces cálidas"
    ),
}


def _p(nombre, precio, precio_anterior=None, destacado=False, descripcion="", **extra):
    return {
        "nombre": nombre,
        "precio": Decimal(precio),
        "precio_anterior": Decimal(precio_anterior) if precio_anterior else None,
        "es_destacado": destacado,
        "descripcion": descripcion,
        **extra,
    }


CATALOGO = [
    {
        "nombre": "Pesebres",
        "descripcion": "Nacimientos artesanales para el centro de tu Navidad.",
        "productos": [
            _p(
                "Pesebre ayacuchano de retablo",
                "189.90",
                "229.90",
                destacado=True,
                descripcion="Retablo pintado a mano por artesanos de Ayacucho, 35 cm de alto.",
            ),
            _p(
                "Nacimiento de cerámica de 11 piezas",
                "149.90",
                destacado=True,
                descripcion="Cerámica esmaltada: el Niño, la Virgen, San José y los Reyes Magos.",
            ),
            _p(
                "Pesebre de madera tallada",
                "259.00",
                descripcion="Establo y figuras talladas en madera de cedro.",
            ),
            _p(
                "Niño Manuelito de resina 20 cm",
                "59.90",
                "69.90",
                descripcion="Niño Manuelito al estilo cusqueño, con ropón bordado.",
            ),
            _p(
                "Portal de Belén en sillar",
                "219.00",
                descripcion="Portal tallado en sillar arequipeño, para figuras de hasta 15 cm.",
            ),
        ],
    },
    {
        "nombre": "Árboles de Navidad",
        "descripcion": "Árboles frondosos que duran muchas temporadas.",
        "productos": [
            _p(
                "Árbol Pino Alpino 1.80 m",
                "399.90",
                "499.90",
                destacado=True,
                descripcion="Ramas tupidas con puntas de PE y base metálica plegable.",
            ),
            _p(
                "Árbol nevado 1.50 m",
                "289.90",
                descripcion="Ramas con efecto nieve y piñas decorativas.",
            ),
            _p(
                "Árbol de mesa 60 cm",
                "79.90",
                descripcion="Ideal para escritorios y espacios pequeños.",
            ),
            _p(
                "Pie de árbol tejido",
                "49.90",
                descripcion="Falda tejida en tonos crema para cubrir la base del árbol.",
            ),
            _p(
                "Árbol edición Navidad pasada",
                "199.90",
                descripcion="Modelo de la campaña anterior, fuera de temporada.",
                fuera_de_temporada=True,
            ),
        ],
    },
    {
        "nombre": "Luces",
        "descripcion": "Iluminación cálida para dentro y fuera de casa.",
        "productos": [
            _p(
                "Guirnalda LED cálida 10 m",
                "39.90",
                destacado=True,
                descripcion="100 LED de luz cálida con 8 modos de encendido.",
            ),
            _p(
                "Cortina de luces 3 × 2 m",
                "69.90",
                "89.90",
                descripcion="Cortina LED para ventanas y paredes, con control remoto.",
            ),
            _p(
                "Luces solares para jardín",
                "59.90",
                descripcion="Se cargan de día y se encienden solas al anochecer.",
            ),
            _p(
                "Estrella luminosa para punta",
                "34.90",
                destacado=True,
                descripcion="Estrella dorada con LED para coronar el árbol.",
            ),
            _p(
                "Proyector de copos de nieve",
                "84.90",
                "99.90",
                descripcion="Proyecta copos en movimiento sobre fachadas y paredes interiores.",
            ),
        ],
    },
    {
        "nombre": "Adornos",
        "descripcion": "Esferas, coronas y figuras para vestir el árbol.",
        "productos": [
            _p(
                "Set de 12 esferas rojas 8 cm",
                "44.90",
                "54.90",
                destacado=True,
                descripcion="Esferas irrompibles con acabado brillante, mate y escarchado.",
            ),
            _p(
                "Esferas doradas de vidrio x6",
                "52.90",
                descripcion="Vidrio soplado con detalles pintados a mano.",
            ),
            _p(
                "Ángeles de tela andina x4",
                "36.90",
                destacado=True,
                descripcion="Ángeles hechos con textiles andinos para colgar.",
            ),
            _p(
                "Corona navideña de pino 45 cm",
                "89.90",
                descripcion="Corona con piñas, bayas rojas y lazo dorado.",
            ),
        ],
    },
    {
        "nombre": "Decoración de mesa",
        "descripcion": "Detalles para la cena de Nochebuena.",
        "productos": [
            _p(
                "Camino de mesa bordado",
                "64.90",
                destacado=True,
                descripcion="Lino con bordados de hojas de acebo, 180 × 35 cm.",
            ),
            _p(
                "Centro de mesa con velas",
                "99.90",
                "119.90",
                descripcion="Arreglo de pino natural preservado con tres velas.",
            ),
            _p(
                "Set de 6 servilletas navideñas",
                "29.90",
                descripcion="Servilletas de algodón con estampado de estrellas.",
            ),
            _p(
                "Portavelas de cerámica",
                "24.90",
                descripcion="Portavelas en forma de casita con luz de té incluida.",
            ),
            _p(
                "Mantel navideño descontinuado",
                "79.90",
                descripcion="Mantel de la colección anterior, retirado de la venta.",
                activo=False,
            ),
        ],
    },
]


def _texto_alternativo(public_id, producto):
    descripcion = DESCRIPCION_IMAGENES.get(public_id)
    if descripcion:
        return f"Imagen de referencia para {producto}: {descripcion}"
    return f"Imagen de referencia para {producto}"


class Command(BaseCommand):
    help = (
        "Carga 5 categorías y 24 productos navideños de prueba usando las imágenes ya subidas "
        "a Cloudinary (datos/imagenes_base.json). No sube imágenes. Se puede ejecutar varias "
        "veces: actualiza los datos por slug sin duplicarlos."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Borra antes las categorías y productos de prueba (solo los de este comando).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        imagenes = [imagen["public_id"] for imagen in obtener_imagenes_base()]
        if not imagenes:
            raise CommandError(
                "No hay imágenes base registradas. Súbelas primero con "
                "'python manage.py subir_imagenes_base <carpeta>'."
            )

        if options["limpiar"]:
            self._limpiar()

        hoy = timezone.localdate()
        resumen = {"categorias": 0, "productos": 0}
        indice = 0

        for orden, datos in enumerate(CATALOGO, start=1):
            categoria, creada = Categoria.objects.update_or_create(
                slug=slugify(datos["nombre"]),
                defaults={
                    "nombre": datos["nombre"],
                    "descripcion": datos["descripcion"],
                    "imagen": imagenes[(orden - 1) % len(imagenes)],
                    "orden": orden,
                    "es_destacada": True,
                    "activa": True,
                },
            )
            resumen["categorias"] += creada

            for producto_datos in datos["productos"]:
                producto_datos = dict(producto_datos)
                fuera_de_temporada = producto_datos.pop("fuera_de_temporada", False)
                producto, creado = Producto.objects.update_or_create(
                    slug=slugify(producto_datos["nombre"]),
                    defaults={
                        "activo": True,
                        **producto_datos,
                        "categoria": categoria,
                        "disponible_desde": hoy - timedelta(days=400)
                        if fuera_de_temporada
                        else None,
                        "disponible_hasta": hoy - timedelta(days=30)
                        if fuera_de_temporada
                        else None,
                    },
                )
                resumen["productos"] += creado

                public_id = imagenes[indice % len(imagenes)]
                ImagenProducto.objects.update_or_create(
                    producto=producto,
                    es_principal=True,
                    defaults={
                        "imagen": public_id,
                        "texto_alternativo": _texto_alternativo(public_id, producto.nombre),
                        "orden": 0,
                    },
                )
                indice += 1

        total = sum(len(datos["productos"]) for datos in CATALOGO)
        self.stdout.write(
            self.style.SUCCESS(
                f"Datos de prueba listos: {len(CATALOGO)} categorías ({resumen['categorias']} "
                f"nuevas) y {total} productos ({resumen['productos']} nuevos), con "
                f"{len(imagenes)} imagen(es) base."
            )
        )

    def _limpiar(self):
        slugs_productos = [
            slugify(producto["nombre"]) for datos in CATALOGO for producto in datos["productos"]
        ]
        slugs_categorias = [slugify(datos["nombre"]) for datos in CATALOGO]
        _, productos = Producto.objects.filter(slug__in=slugs_productos).delete()
        _, categorias = (
            Categoria.objects.filter(slug__in=slugs_categorias)
            .exclude(productos__isnull=False)
            .delete()
        )
        self.stdout.write(
            f"Limpieza: {productos.get('catalogo.Producto', 0)} productos y "
            f"{categorias.get('catalogo.Categoria', 0)} categorías de prueba borrados."
        )
