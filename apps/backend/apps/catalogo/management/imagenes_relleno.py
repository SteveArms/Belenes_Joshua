import math
import textwrap
import unicodedata
from io import BytesIO

import cloudinary.uploader
from PIL import Image, ImageDraw, ImageFont

CARPETA_PRODUCTOS = "belenes-joshua/productos"
CARPETA_CATEGORIAS = "belenes-joshua/categorias"

MARINO = "#224D73"
DORADO = "#B38E46"
OLIVO = "#728258"
MARINO_OSCURO = "#00365B"
BLANCO = "#FFFFFF"
COLORES = (MARINO, OLIVO, DORADO)

# Texto oscuro sobre dorado: el blanco no llega a un contraste legible.
COLOR_TEXTO = {MARINO: BLANCO, OLIVO: BLANCO, DORADO: MARINO_OSCURO}

FUENTES = ("DejaVuSans.ttf", "arial.ttf", "Arial.ttf", "LiberationSans-Regular.ttf")


def _estrella(cx, cy, radio_exterior, radio_interior):
    puntos = []
    for indice in range(10):
        radio = radio_exterior if indice % 2 == 0 else radio_interior
        angulo = math.pi / 2 + indice * math.pi / 5
        puntos.append((cx + radio * math.cos(angulo), cy - radio * math.sin(angulo)))
    return puntos


def _fuente_y_texto(texto, tamano):
    for nombre in FUENTES:
        try:
            return ImageFont.truetype(nombre, tamano), texto
        except OSError:
            continue
    # La fuente integrada de Pillow no tiene tildes ni eñes.
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return ImageFont.load_default(size=tamano), sin_tildes


def generar(texto, color, ancho=800, alto=800):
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
    dibujo.multiline_text(
        (ancho / 2, alto * 0.68),
        "\n".join(textwrap.wrap(texto, width=18)),
        font=fuente,
        fill=color_texto,
        anchor="mm",
        align="center",
        spacing=lado // 50,
    )

    buffer = BytesIO()
    imagen.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()


def subir(carpeta, slug, texto, color, ancho=800, alto=800):
    respuesta = cloudinary.uploader.upload(
        generar(texto, color, ancho, alto),
        public_id=f"{carpeta}/{slug}",
        asset_folder=carpeta,
        overwrite=False,
        resource_type="image",
    )
    return f"image/upload/v{respuesta['version']}/{respuesta['public_id']}.{respuesta['format']}"


def es_relleno(public_id):
    return str(public_id).startswith((f"{CARPETA_PRODUCTOS}/", f"{CARPETA_CATEGORIAS}/"))
