from datetime import timedelta
from decimal import Decimal

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.catalogo.tests.fabricas import crear_categoria, crear_imagen, crear_producto

API = "/api/catalogo"
URL_IMAGEN = "https://res.cloudinary.com/nube-de-pruebas/image/upload/f_auto,q_auto/v1/catalogo"


class CategoriasApiTests(TestCase):
    def setUp(self):
        crear_categoria(
            nombre="Luces",
            descripcion="Guirnaldas y estrellas",
            es_destacada=True,
            imagen="catalogo/categorias/luces.png",
        )
        crear_categoria(nombre="Regalos")
        crear_categoria(nombre="Inactiva", es_destacada=True, activa=False)

    def test_todas_las_activas_con_su_formato(self):
        respuesta = self.client.get(f"{API}/categorias/")

        self.assertEqual(respuesta.status_code, 200)
        luces, regalos = respuesta.json()
        self.assertEqual(
            luces,
            {
                "id": luces["id"],
                "nombre": "Luces",
                "slug": "luces",
                "descripcion": "Guirnaldas y estrellas",
                "imagen": f"{URL_IMAGEN}/categorias/luces.png",
            },
        )
        self.assertIsNone(regalos["imagen"])

    def test_solo_destacadas(self):
        respuesta = self.client.get(f"{API}/categorias/?destacadas=true")
        self.assertEqual([c["nombre"] for c in respuesta.json()], ["Luces"])

    def test_parametro_invalido(self):
        respuesta = self.client.get(f"{API}/categorias/?destacadas=quizas")
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.json()["error"], "datos_invalidos")


class ProductosApiTests(TestCase):
    def setUp(self):
        self.adornos = crear_categoria(nombre="Adornos")
        self.esfera = crear_producto(
            self.adornos,
            nombre="Esfera dorada",
            precio=Decimal("29.90"),
            precio_anterior=Decimal("39.90"),
            es_destacado=True,
            descripcion="Esfera de vidrio pintada a mano.",
            descripcion_corta="Vidrio soplado y pintado a mano",
        )
        crear_imagen(
            self.esfera, nombre="esfera.png", es_principal=True, texto_alternativo="Esfera dorada"
        )
        crear_imagen(self.esfera, nombre="detalle.png", orden=1, texto_alternativo="Detalle")

    def test_formato_de_la_tarjeta(self):
        respuesta = self.client.get(f"{API}/productos/destacados/")

        self.assertEqual(
            respuesta.json(),
            [
                {
                    "id": self.esfera.pk,
                    "nombre": "Esfera dorada",
                    "slug": "esfera-dorada",
                    "precio": "29.90",
                    "precio_anterior": "39.90",
                    "porcentaje_descuento": 25,
                    "imagen_principal": {
                        "url": f"{URL_IMAGEN}/productos/esfera.png",
                        "texto_alternativo": "Esfera dorada",
                    },
                    "categoria": {"nombre": "Adornos", "slug": "adornos"},
                }
            ],
        )

    def test_listado_paginado_de_12(self):
        for numero in range(13):
            crear_producto(self.adornos, nombre=f"Extra {numero}")

        primera = self.client.get(f"{API}/productos/?orden=nombre").json()
        segunda = self.client.get(primera["next"]).json()

        self.assertEqual(
            (primera["count"], primera["total_paginas"], primera["pagina"]), (14, 2, 1)
        )
        self.assertEqual(len(primera["results"]), 12)
        self.assertIsNone(primera["previous"])
        self.assertIn("pagina=2", primera["next"])
        self.assertIn("orden=nombre", primera["next"])
        self.assertEqual(len(segunda["results"]), 2)
        self.assertIsNone(segunda["next"])
        self.assertNotIn("pagina=", segunda["previous"])

    def test_filtros_por_query_params(self):
        crear_producto(self.adornos, nombre="Ángel", precio=Decimal("12.00"))
        crear_producto(crear_categoria(nombre="Luces"), nombre="Guirnalda", precio=Decimal("45.00"))

        def nombres(query):
            return [
                p["nombre"] for p in self.client.get(f"{API}/productos/?{query}").json()["results"]
            ]

        self.assertEqual(nombres("categoria=luces"), ["Guirnalda"])
        self.assertEqual(nombres("precio_min=20&precio_max=40"), ["Esfera dorada"])
        self.assertEqual(nombres("q=vidrio"), ["Esfera dorada"])
        self.assertEqual(nombres("con_descuento=true"), ["Esfera dorada"])
        self.assertEqual(nombres("orden=precio_asc"), ["Ángel", "Esfera dorada", "Guirnalda"])

    def test_parametros_invalidos(self):
        for query in (
            "orden=aleatorio",
            "precio_min=abc",
            "precio_min=50&precio_max=10",
            "precio_max=-1",
            "pagina=0",
        ):
            with self.subTest(query=query):
                respuesta = self.client.get(f"{API}/productos/?{query}")
                self.assertEqual(respuesta.status_code, 400)
                self.assertEqual(respuesta.json()["error"], "datos_invalidos")

    def test_pagina_que_no_existe(self):
        respuesta = self.client.get(f"{API}/productos/?pagina=5")
        self.assertEqual(respuesta.status_code, 404)
        self.assertEqual(respuesta.json()["error"], "pagina_invalida")

    def test_detalle_con_descripcion_e_imagenes_ordenadas(self):
        respuesta = self.client.get(f"{API}/productos/esfera-dorada/")

        self.assertEqual(respuesta.status_code, 200)
        datos = respuesta.json()
        self.assertEqual(datos["descripcion"], "Esfera de vidrio pintada a mano.")
        self.assertEqual(datos["descripcion_corta"], "Vidrio soplado y pintado a mano")
        self.assertEqual(
            datos["imagenes"],
            [
                {"url": f"{URL_IMAGEN}/productos/esfera.png", "texto_alternativo": "Esfera dorada"},
                {"url": f"{URL_IMAGEN}/productos/detalle.png", "texto_alternativo": "Detalle"},
            ],
        )
        self.assertEqual(datos["imagen_principal"], datos["imagenes"][0])

    def test_relacionados(self):
        crear_producto(self.adornos, nombre="Ángel")
        crear_producto(crear_categoria(nombre="Luces"), nombre="Guirnalda")

        respuesta = self.client.get(f"{API}/productos/esfera-dorada/relacionados/")

        self.assertEqual([p["nombre"] for p in respuesta.json()], ["Ángel"])

    def test_404_si_no_existe_o_esta_inactivo(self):
        crear_producto(self.adornos, nombre="Retirado", activo=False)
        for slug in ("no-existe", "retirado"):
            for sufijo in ("", "relacionados/"):
                with self.subTest(slug=slug, sufijo=sufijo):
                    respuesta = self.client.get(f"{API}/productos/{slug}/{sufijo}")
                    self.assertEqual(respuesta.status_code, 404)
                    self.assertEqual(respuesta.json()["error"], "producto_no_encontrado")
                    self.assertTrue(respuesta.json()["detalle"])

    def test_consultas_constantes(self):
        for numero in range(6):
            producto = crear_producto(self.adornos, nombre=f"Producto {numero}", es_destacado=True)
            crear_imagen(producto)
            crear_imagen(producto, nombre="otra.png")
        consultas = {
            f"{API}/productos/": 3,
            f"{API}/productos/destacados/": 2,
            f"{API}/productos/esfera-dorada/": 2,
            f"{API}/productos/esfera-dorada/relacionados/": 4,
            f"{API}/categorias/": 1,
        }
        for url, esperadas in consultas.items():
            with self.subTest(url=url), self.assertNumQueries(esperadas):
                self.client.get(url)


class AccesoPublicoTests(TestCase):
    URLS = (
        f"{API}/categorias/",
        f"{API}/productos/",
        f"{API}/productos/destacados/",
    )

    def test_funciona_con_una_cookie_de_sesion_caducada(self):
        self.client.cookies["access"] = "token-invalido"
        for url in self.URLS:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_solo_acepta_get(self):
        crear_producto(nombre="Esfera")
        for url in (*self.URLS, f"{API}/productos/esfera/"):
            with self.subTest(url=url):
                respuesta = self.client.post(url)
                self.assertEqual(respuesta.status_code, 405)
                self.assertEqual(respuesta.json()["error"], "metodo_no_permitido")


class VisibilidadApiTests(TestCase):
    def test_inactivos_y_fuera_de_temporada_no_aparecen_en_ningun_endpoint(self):
        hoy = timezone.localdate()
        categoria = crear_categoria(nombre="Adornos")
        visible = crear_producto(categoria, nombre="Visible", es_destacado=True)
        ocultos = [
            crear_producto(categoria, nombre="Inactivo", activo=False, es_destacado=True),
            crear_producto(
                categoria, nombre="Pasado", es_destacado=True, disponible_hasta=hoy - timedelta(1)
            ),
            crear_producto(
                categoria, nombre="Futuro", es_destacado=True, disponible_desde=hoy + timedelta(1)
            ),
        ]
        crear_producto(categoria, nombre="Hermano")

        listados = {
            "productos": [
                p["slug"] for p in self.client.get(f"{API}/productos/").json()["results"]
            ],
            "destacados": [
                p["slug"] for p in self.client.get(f"{API}/productos/destacados/").json()
            ],
            "relacionados": [
                p["slug"]
                for p in self.client.get(f"{API}/productos/{visible.slug}/relacionados/").json()
            ],
            "busqueda": [
                p["slug"] for p in self.client.get(f"{API}/productos/?q=a").json()["results"]
            ],
        }
        for oculto in ocultos:
            for nombre, slugs in listados.items():
                with self.subTest(producto=oculto.nombre, endpoint=nombre):
                    self.assertNotIn(oculto.slug, slugs)
            with self.subTest(producto=oculto.nombre, endpoint="detalle"):
                respuesta = self.client.get(f"{API}/productos/{oculto.slug}/")
                self.assertEqual(respuesta.status_code, 404)
                self.assertEqual(respuesta.json()["error"], "producto_no_encontrado")


class PorcentajeDescuentoApiTests(TestCase):
    def test_se_calcula_en_el_backend_y_redondea_a_la_mitad_hacia_arriba(self):
        categoria = crear_categoria()
        casos = {
            "Esfera": ("29.90", "39.90", 25),
            "Corona": ("87.50", "100.00", 13),
            "Guirnalda": ("10.00", "30.00", 67),
            "Estrella": ("50.00", "100.00", 50),
            "Sin descuento": ("20.00", None, None),
        }
        for nombre, (precio, anterior, _) in casos.items():
            crear_producto(
                categoria,
                nombre=nombre,
                precio=Decimal(precio),
                precio_anterior=Decimal(anterior) if anterior else None,
            )

        resultados = self.client.get(f"{API}/productos/").json()["results"]

        porcentajes = {p["nombre"]: p["porcentaje_descuento"] for p in resultados}
        self.assertEqual(porcentajes, {nombre: caso[2] for nombre, caso in casos.items()})


class ConsultasListadoTests(TestCase):
    def consultas_del_listado(self, cantidad):
        categoria = crear_categoria(nombre=f"Categoría {cantidad}")
        for numero in range(cantidad):
            producto = crear_producto(categoria, nombre=f"Producto {cantidad}-{numero}")
            crear_imagen(producto)
            crear_imagen(producto, nombre="otra.png", orden=1)
        with CaptureQueriesContext(connection) as consultas:
            respuesta = self.client.get(f"{API}/productos/")
        self.assertEqual(respuesta.status_code, 200)
        return len(consultas)

    def test_no_crece_con_la_cantidad_de_productos(self):
        pocas = self.consultas_del_listado(2)
        muchas = self.consultas_del_listado(30)
        self.assertEqual(pocas, muchas)
