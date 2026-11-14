from io import BytesIO, StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase
from PIL import Image

from apps.catalogo.models import Categoria, ImagenProducto, Producto
from apps.catalogo.services import obtener_productos_destacados


class CargarDatosPruebaTests(TestCase):
    def setUp(self):
        self.subidas = {}
        parche = mock.patch("cloudinary.uploader.upload", side_effect=self._subir)
        self.upload = parche.start()
        self.addCleanup(parche.stop)

    def _subir(self, contenido, public_id, **opciones):
        self.subidas[public_id] = contenido
        return {"public_id": public_id, "version": 100 + len(self.subidas), "format": "png"}

    def public_ids_guardados(self):
        return {imagen.imagen.public_id for imagen in ImagenProducto.objects.all()}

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

    def test_sube_imagenes_validas_a_las_carpetas_del_catalogo(self):
        self.cargar()

        self.assertEqual(ImagenProducto.objects.filter(es_principal=True).count(), 20)
        imagen = ImagenProducto.objects.select_related("producto").first()
        public_id = f"belenes-joshua/productos/{imagen.producto.slug}"
        self.assertEqual(imagen.imagen.public_id, public_id)
        with Image.open(BytesIO(self.subidas[public_id])) as archivo:
            self.assertEqual(archivo.size, (800, 800))
        self.assertTrue(imagen.texto_alternativo)
        self.assertEqual(
            Categoria.objects.get(slug="luces").imagen.public_id, "belenes-joshua/categorias/luces"
        )

    def test_ejecutarlo_dos_veces_no_duplica_ni_vuelve_a_subir(self):
        self.cargar()
        subidas = self.upload.call_count
        public_ids = self.public_ids_guardados()

        self.cargar()

        self.assertEqual(self.upload.call_count, subidas)
        self.assertEqual(Categoria.objects.count(), 5)
        self.assertEqual(Producto.objects.count(), 20)
        self.assertEqual(self.public_ids_guardados(), public_ids)

    def test_regenerar_sobrescribe_los_mismos_public_id(self):
        self.cargar()
        public_ids = set(self.subidas)

        self.cargar("--regenerar-imagenes")

        self.assertEqual(set(self.subidas), public_ids)
        self.assertEqual(self.upload.call_count, 2 * len(public_ids))
        self.assertTrue(all(llamada.kwargs["overwrite"] for llamada in self.upload.call_args_list))
        self.assertEqual(ImagenProducto.objects.count(), 20)
