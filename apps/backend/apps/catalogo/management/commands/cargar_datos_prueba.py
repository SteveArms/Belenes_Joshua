import math
import textwrap
import unicodedata
from decimal import Decimal
from io import BytesIO

import cloudinary.uploader
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from PIL import Image, ImageDraw, ImageFont

from apps.catalogo.models import Categoria, ImagenProducto, Producto

MARINO = "#224D73"
DORADO = "#B38E46"
OLIVO = "#728258"
MARINO_OSCURO = "#00365B"
BLANCO = "#FFFFFF"

# Texto oscuro sobre dorado: el blanco no llega a un contraste legible.
COLOR_TEXTO = {MARINO: BLANCO, OLIVO: BLANCO, DORADO: MARINO_OSCURO}


def _p(nombre, precio, precio_anterior=None, destacado=False, descripcion=""):
    return {
        "nombre": nombre,
        "precio": Decimal(precio),
        "precio_anterior": Decimal(precio_anterior) if precio_anterior else None,
        "es_destacado": destacado,
        "descripcion": descripcion,
    }


CATALOGO = [
    {
        "nombre": "Pesebres",
        "descripcion": "Nacimientos artesanales para el centro de tu Navidad.",
        "color": MARINO,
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
        ],
    },
    {
        "nombre": "Árboles de Navidad",
        "descripcion": "Árboles frondosos que duran muchas temporadas.",
        "color": OLIVO,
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
        ],
    },
    {
        "nombre": "Luces",
        "descripcion": "Iluminación cálida para dentro y fuera de casa.",
        "color": DORADO,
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
        ],
    },
    {
        "nombre": "Adornos",
        "descripcion": "Esferas, coronas y figuras para vestir el árbol.",
        "color": MARINO,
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
        "color": OLIVO,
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
        ],
    },
]

COLORES_PRODUCTO = [MARINO, DORADO, OLIVO]


def _estrella(cx, cy, radio_externo, radio_interno):
    puntos = []
    for i in range(10):
        radio = radio_externo if i % 2 == 0 else radio_interno
        angulo = math.pi / 2 + i * math.pi / 5
        puntos.append((cx + radio * math.cos(angulo), cy - radio * math.sin(angulo)))
    return puntos


FUENTES = ("DejaVuSans.ttf", "arial.ttf", "Arial.ttf", "LiberationSans-Regular.ttf")


def _fuente_y_texto(texto, tamano):
    for nombre in FUENTES:
        try:
            return ImageFont.truetype(nombre, tamano), texto
        except OSError:
            continue
    # La fuente integrada de Pillow no tiene tildes ni eñes.
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return ImageFont.load_default(size=tamano), sin_tildes


def generar_placeholder(texto, color, ancho=800, alto=800):
    imagen = Image.new("RGB", (ancho, alto), color)
    dibujo = ImageDraw.Draw(imagen)
    color_texto = COLOR_TEXTO[color]

    lado = min(ancho, alto)
    dibujo.polygon(
        _estrella(ancho / 2, alto * 0.36, lado * 0.16, lado * 0.065),
        outline=color_texto,
        width=max(3, lado // 160),
    )

    fuente, texto = _fuente_y_texto(texto, lado // 14)
    lineas = textwrap.wrap(texto, width=18)
    dibujo.multiline_text(
        (ancho / 2, alto * 0.68),
        "\n".join(lineas),
        font=fuente,
        fill=color_texto,
        anchor="mm",
        align="center",
        spacing=lado // 50,
    )

    buffer = BytesIO()
    imagen.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def subir_placeholder(public_id, contenido):
    respuesta = cloudinary.uploader.upload(
        contenido, public_id=public_id, overwrite=True, invalidate=True, resource_type="image"
    )
    return f"image/upload/v{respuesta['version']}/{respuesta['public_id']}.{respuesta['format']}"


class Command(BaseCommand):
    help = (
        "Carga categorías y productos navideños de prueba con imágenes de relleno. "
        "Se puede ejecutar varias veces: actualiza los datos por slug sin duplicarlos."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--regenerar-imagenes",
            action="store_true",
            help="Vuelve a generar las imágenes de las categorías y productos de prueba.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        regenerar = options["regenerar_imagenes"]
        resumen = {"categorias": 0, "productos": 0, "imagenes": 0}
        indice_producto = 0

        for orden, datos in enumerate(CATALOGO, start=1):
            categoria, creada = Categoria.objects.update_or_create(
                slug=slugify(datos["nombre"]),
                defaults={
                    "nombre": datos["nombre"],
                    "descripcion": datos["descripcion"],
                    "orden": orden,
                    "es_destacada": True,
                    "activa": True,
                },
            )
            resumen["categorias"] += creada
            if regenerar or not categoria.imagen:
                categoria.imagen = subir_placeholder(
                    f"belenes-joshua/categorias/{categoria.slug}",
                    generar_placeholder(categoria.nombre, datos["color"], ancho=1200, alto=800),
                )
                categoria.save(update_fields=["imagen"])

            for producto_datos in datos["productos"]:
                producto, creado = Producto.objects.update_or_create(
                    slug=slugify(producto_datos["nombre"]),
                    defaults={**producto_datos, "categoria": categoria, "activo": True},
                )
                resumen["productos"] += creado

                if regenerar:
                    producto.imagenes.all().delete()
                if not producto.imagenes.exists():
                    color = COLORES_PRODUCTO[indice_producto % len(COLORES_PRODUCTO)]
                    ImagenProducto.objects.create(
                        producto=producto,
                        imagen=subir_placeholder(
                            f"belenes-joshua/productos/{producto.slug}",
                            generar_placeholder(producto.nombre, color),
                        ),
                        texto_alternativo=producto.nombre,
                        orden=0,
                        es_principal=True,
                    )
                    resumen["imagenes"] += 1
                indice_producto += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Datos de prueba listos. Nuevos: "
                f"{resumen['categorias']} categorías, {resumen['productos']} productos, "
                f"{resumen['imagenes']} imágenes."
            )
        )
