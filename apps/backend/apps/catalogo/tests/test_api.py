from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.utils import timezone

from apps.catalogo.tests.fabricas import crear_categoria, crear_imagen, crear_producto

URL_CATEGORIAS = "/api/catalogo/categorias/destacadas/"
URL_PRODUCTOS = "/api/catalogo/productos/destacados/"


class CategoriasDestacadasApiTests(TestCase):
    def test_solo_devuelve_activas_y_destacadas(self):
        crear_categoria(nombre="Pesebres", es_destacada=True)
        crear_categoria(nombre="No destacada")
        crear_categoria(nombre="Inactiva", es_destacada=True, activa=False)

        respuesta = self.client.get(URL_CATEGORIAS)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([c["nombre"] for c in respuesta.json()], ["Pesebres"])

    def test_formato_con_url_absoluta(self):
        categoria = crear_categoria(
            nombre="Luces", es_destacada=True, imagen="catalogo/categorias/luces.png"
        )

        respuesta = self.client.get(URL_CATEGORIAS)

        self.assertEqual(
            respuesta.json(),
            [
                {
                    "id": categoria.pk,
                    "nombre": "Luces",
                    "slug": "luces",
                    "imagen": "https://res.cloudinary.com/nube-de-pruebas/image/upload/v1/catalogo/categorias/luces.png",
                }
            ],
        )

    def test_imagen_nula_si_no_tiene(self):
        crear_categoria(es_destacada=True)
        self.assertIsNone(self.client.get(URL_CATEGORIAS).json()[0]["imagen"])


class ProductosDestacadosApiTests(TestCase):
    def setUp(self):
        self.categoria = crear_categoria(nombre="Adornos")

    def test_solo_devuelve_activos_destacados_y_en_temporada(self):
        hoy = timezone.localdate()
        crear_producto(self.categoria, nombre="Visible", es_destacado=True)
        crear_producto(self.categoria, nombre="No destacado")
        crear_producto(self.categoria, nombre="Inactivo", es_destacado=True, activo=False)
        crear_producto(
            self.categoria,
            nombre="Temporada pasada",
            es_destacado=True,
            disponible_hasta=hoy - timedelta(days=1),
        )
        crear_producto(
            self.categoria,
            nombre="Temporada futura",
            es_destacado=True,
            disponible_desde=hoy + timedelta(days=1),
        )
        crear_producto(
            crear_categoria(nombre="Oculta", activa=False),
            nombre="De categoría inactiva",
            es_destacado=True,
        )

        respuesta = self.client.get(URL_PRODUCTOS)

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([p["nombre"] for p in respuesta.json()], ["Visible"])

    def test_formato_de_la_respuesta(self):
        producto = crear_producto(
            self.categoria,
            nombre="Esfera dorada",
            precio=Decimal("29.90"),
            precio_anterior=Decimal("39.90"),
            es_destacado=True,
        )
        crear_imagen(
            producto, nombre="esfera.png", es_principal=True, texto_alternativo="Esfera dorada"
        )

        respuesta = self.client.get(URL_PRODUCTOS)

        self.assertEqual(
            respuesta.json(),
            [
                {
                    "id": producto.pk,
                    "nombre": "Esfera dorada",
                    "slug": "esfera-dorada",
                    "precio": "29.90",
                    "precio_anterior": "39.90",
                    "porcentaje_descuento": 25,
                    "imagen_principal": {
                        "url": "https://res.cloudinary.com/nube-de-pruebas/image/upload/v1/catalogo/productos/esfera.png",
                        "texto_alternativo": "Esfera dorada",
                    },
                    "categoria": {"nombre": "Adornos", "slug": "adornos"},
                }
            ],
        )

    def test_sin_descuento_ni_imagen(self):
        crear_producto(self.categoria, es_destacado=True)
        producto = self.client.get(URL_PRODUCTOS).json()[0]
        self.assertIsNone(producto["precio_anterior"])
        self.assertIsNone(producto["porcentaje_descuento"])
        self.assertIsNone(producto["imagen_principal"])

    def test_devuelve_como_maximo_ocho(self):
        for numero in range(10):
            crear_producto(self.categoria, nombre=f"Producto {numero}", es_destacado=True)
        self.assertEqual(len(self.client.get(URL_PRODUCTOS).json()), 8)

    def test_consultas_constantes(self):
        for numero in range(6):
            crear_imagen(
                crear_producto(self.categoria, nombre=f"Producto {numero}", es_destacado=True)
            )
        with self.assertNumQueries(2):
            self.client.get(URL_PRODUCTOS)


class AccesoPublicoTests(TestCase):
    def test_funciona_con_una_cookie_de_sesion_caducada(self):
        self.client.cookies["access"] = "token-invalido"
        self.assertEqual(self.client.get(URL_PRODUCTOS).status_code, 200)
        self.assertEqual(self.client.get(URL_CATEGORIAS).status_code, 200)

    def test_solo_acepta_get(self):
        for url in (URL_CATEGORIAS, URL_PRODUCTOS):
            respuesta = self.client.post(url)
            self.assertEqual(respuesta.status_code, 405)
            self.assertEqual(respuesta.json()["error"], "metodo_no_permitido")
