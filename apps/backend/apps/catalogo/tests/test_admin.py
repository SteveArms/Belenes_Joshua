from io import BytesIO
from unittest import mock

from cloudinary import CloudinaryResource
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase
from PIL import Image

from apps.catalogo.campos import TAMANO_MAXIMO_IMAGEN, validar_archivo_imagen
from apps.catalogo.models import ImagenProducto, Producto
from apps.catalogo.tests.fabricas import crear_categoria, crear_imagen, crear_producto


def _png(nombre="foto.png"):
    buffer = BytesIO()
    Image.new("RGB", (4, 4), "red").save(buffer, format="PNG")
    return SimpleUploadedFile(nombre, buffer.getvalue(), content_type="image/png")


class ValidacionImagenTests(SimpleTestCase):
    def test_acepta_los_formatos_permitidos(self):
        for nombre in ("a.jpg", "b.jpeg", "c.png", "d.webp", "E.JPG"):
            validar_archivo_imagen(SimpleUploadedFile(nombre, b"x"))

    def test_rechaza_otros_formatos(self):
        for nombre in ("a.gif", "b.svg", "c.pdf", "sin-extension"):
            with self.assertRaises(ValidationError) as contexto:
                validar_archivo_imagen(SimpleUploadedFile(nombre, b"x"))
            self.assertEqual(contexto.exception.code, "formato_imagen")

    def test_rechaza_imagenes_de_mas_de_5_mb(self):
        archivo = SimpleUploadedFile("grande.png", b"0" * (TAMANO_MAXIMO_IMAGEN + 1))
        with self.assertRaises(ValidationError) as contexto:
            validar_archivo_imagen(archivo)
        self.assertEqual(contexto.exception.code, "tamano_imagen")

    def test_ignora_los_public_id_existentes(self):
        validar_archivo_imagen("belenes-joshua/base/hero-pesebre")


class AdminCatalogoTests(TestCase):
    def setUp(self):
        admin = get_user_model().objects.create_superuser(
            email="admin@ejemplo.com", password="clave-segura-1"
        )
        self.client.force_login(admin)
        parche = mock.patch(
            "cloudinary.uploader.upload_resource",
            return_value=CloudinaryResource(
                public_id="belenes-joshua/productos/nueva",
                version=7,
                format="png",
                type="upload",
                resource_type="image",
            ),
        )
        self.upload_resource = parche.start()
        self.addCleanup(parche.stop)
        self.categoria = crear_categoria(imagen="belenes-joshua/categorias/adornos")

    def _alta_producto(self, archivo=None, variantes=None):
        variantes = (
            [{"nombre": "Único", "precio": "12.50", "activa": "on"}]
            if variantes is None
            else variantes
        )
        datos_variantes = {
            "variantes-TOTAL_FORMS": str(len(variantes)),
            "variantes-INITIAL_FORMS": "0",
            "variantes-MIN_NUM_FORMS": "0",
            "variantes-MAX_NUM_FORMS": "1000",
        }
        for indice, variante in enumerate(variantes):
            datos_variantes.update(
                {f"variantes-{indice}-orden": str(indice)}
                | {f"variantes-{indice}-{campo}": valor for campo, valor in variante.items()}
            )
        return self.client.post(
            "/admin/catalogo/producto/add/",
            {
                "nombre": "Esfera dorada",
                "slug": "esfera-dorada",
                "categoria": self.categoria.pk,
                "activo": "on",
                **datos_variantes,
                "imagenes-TOTAL_FORMS": "1" if archivo else "0",
                "imagenes-INITIAL_FORMS": "0",
                "imagenes-MIN_NUM_FORMS": "0",
                "imagenes-MAX_NUM_FORMS": "1000",
                **(
                    {
                        "imagenes-0-imagen": archivo,
                        "imagenes-0-texto_alternativo": "Esfera dorada con brillo",
                        "imagenes-0-orden": "0",
                        "imagenes-0-es_principal": "on",
                    }
                    if archivo
                    else {}
                ),
            },
        )

    def test_paginas_del_admin_muestran_miniaturas(self):
        producto = crear_producto(categoria=self.categoria)
        crear_imagen(producto)
        miniatura = (
            "res.cloudinary.com/nube-de-pruebas/image/upload/c_fill,f_auto,h_160,q_auto,w_160"
        )

        for ruta in (
            "/admin/catalogo/categoria/",
            f"/admin/catalogo/categoria/?padre__id__exact={self.categoria.pk}",
            f"/admin/catalogo/categoria/{self.categoria.pk}/change/",
            "/admin/catalogo/producto/",
            "/admin/catalogo/producto/add/",
        ):
            with self.subTest(ruta=ruta):
                self.assertEqual(self.client.get(ruta).status_code, 200)

        respuesta = self.client.get(f"/admin/catalogo/producto/{producto.pk}/change/")
        self.assertContains(respuesta, miniatura)

    def test_subir_una_imagen_la_guarda_en_la_carpeta_de_productos(self):
        respuesta = self._alta_producto(_png())

        self.assertEqual(respuesta.status_code, 302)
        _, opciones = self.upload_resource.call_args
        self.assertEqual(opciones["folder"], "belenes-joshua/productos")
        imagen = ImagenProducto.objects.get(producto__slug="esfera-dorada")
        self.assertEqual(imagen.imagen.public_id, "belenes-joshua/productos/nueva")

    def test_rechaza_una_imagen_no_permitida_sin_subirla(self):
        respuesta = self._alta_producto(SimpleUploadedFile("animacion.gif", b"GIF89a"))

        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Formato no permitido")
        self.upload_resource.assert_not_called()
        self.assertFalse(Producto.objects.filter(slug="esfera-dorada").exists())

    def test_alta_con_variantes_y_sku_automatico(self):
        respuesta = self._alta_producto(
            variantes=[
                {"nombre": "Nro 0", "precio": "40.00", "activa": "on"},
                {"nombre": "Nro 1", "precio": "60.00", "alto_cm": "18.5", "activa": "on"},
            ]
        )

        self.assertEqual(respuesta.status_code, 302)
        producto = Producto.objects.get(slug="esfera-dorada")
        self.assertEqual(
            list(producto.variantes.values_list("nombre", "sku")),
            [("Nro 0", "ESFERA-DORADA-NRO-0"), ("Nro 1", "ESFERA-DORADA-NRO-1")],
        )

    def test_un_producto_activo_necesita_una_variante_activa(self):
        for variantes in ([], [{"nombre": "Nro 0", "precio": "40.00"}]):
            with self.subTest(variantes=variantes):
                respuesta = self._alta_producto(variantes=variantes)
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, "al menos una variante activa")
        self.assertFalse(Producto.objects.exists())

    def test_listado_muestra_rango_de_precios_y_cantidad_de_variantes(self):
        crear_producto(
            self.categoria,
            nombre="Casa colonial",
            variantes=[
                {"nombre": "Nro 0", "precio": "45.00"},
                {"nombre": "Nro 1", "precio": "65.00"},
                {"nombre": "Nro 2", "precio": "95.00"},
            ],
        )
        crear_producto(self.categoria, nombre="Musgo", precio="12.00")

        respuesta = self.client.get("/admin/catalogo/producto/")

        self.assertContains(respuesta, "PEN 45.00 – 95.00")
        self.assertContains(respuesta, "PEN 12.00")
        self.assertContains(respuesta, '<td class="field-cantidad_variantes">3</td>', html=True)
