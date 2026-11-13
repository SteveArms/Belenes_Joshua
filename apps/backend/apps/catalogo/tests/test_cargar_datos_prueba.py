import shutil
import tempfile
from io import StringIO
from pathlib import Path

from django.core.management import call_command
from django.test import TestCase, override_settings
from PIL import Image

from apps.catalogo.models import Categoria, ImagenProducto, Producto
from apps.catalogo.services import obtener_productos_destacados


class CargarDatosPruebaTests(TestCase):
    def setUp(self):
        media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, media, ignore_errors=True)
        ajustes = override_settings(MEDIA_ROOT=media)
        ajustes.enable()
        self.addCleanup(ajustes.disable)

    def cargar(self, *args):
        call_command("cargar_datos_prueba", *args, stdout=StringIO())

    def test_crea_el_catalogo_de_prueba(self):
        self.cargar()

        self.assertEqual(
            list(Categoria.objects.values_list("nombre", flat=True)),
            ["Pesebres", "Árboles de Navidad", "Luces", "Adornos", "Decoración de mesa"],
        )
        self.assertEqual(Producto.objects.count(), 20)
        self.assertEqual(Producto.objects.filter(es_destacado=True).count(), 8)
        self.assertTrue(Producto.objects.filter(precio_anterior__isnull=False).exists())
        self.assertEqual(len(obtener_productos_destacados()), 8)

    def test_genera_imagenes_validas(self):
        self.cargar()

        self.assertEqual(ImagenProducto.objects.filter(es_principal=True).count(), 20)
        imagen = ImagenProducto.objects.first()
        with Image.open(imagen.imagen.path) as archivo:
            self.assertEqual(archivo.size, (800, 800))
        self.assertTrue(imagen.texto_alternativo)
        self.assertFalse(Categoria.objects.filter(imagen="").exists())

    def test_ejecutarlo_dos_veces_no_duplica(self):
        self.cargar()
        rutas = set(ImagenProducto.objects.values_list("imagen", flat=True))

        self.cargar()

        self.assertEqual(Categoria.objects.count(), 5)
        self.assertEqual(Producto.objects.count(), 20)
        self.assertEqual(set(ImagenProducto.objects.values_list("imagen", flat=True)), rutas)

    def test_regenerar_imagenes_reemplaza_sin_dejar_archivos_huerfanos(self):
        self.cargar()
        imagen = ImagenProducto.objects.first()
        carpeta = Path(imagen.imagen.path).parent

        self.cargar("--regenerar-imagenes")

        self.assertEqual(ImagenProducto.objects.count(), 20)
        self.assertEqual(len(list(carpeta.iterdir())), 20)
