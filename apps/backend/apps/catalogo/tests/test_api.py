from datetime import timedelta
from decimal import Decimal

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.catalogo.models import Categoria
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

    def test_arbol_de_principales_con_subcategorias_anidadas(self):
        luces = Categoria.objects.get(slug="luces")
        crear_categoria(nombre="Guirnaldas", padre=luces, es_destacada=True)

        respuesta = self.client.get(f"{API}/categorias/")

        self.assertEqual(respuesta.status_code, 200)
        principal, regalos = respuesta.json()
        self.assertEqual(
            principal,
            {
                "id": luces.pk,
                "nombre": "Luces",
                "slug": "luces",
                "descripcion": "Guirnaldas y estrellas",
                "imagen": f"{URL_IMAGEN}/categorias/luces.png",
                "subcategorias": [
                    {
                        "id": principal["subcategorias"][0]["id"],
                        "nombre": "Guirnaldas",
                        "slug": "guirnaldas",
                        "descripcion": "",
                        "imagen": None,
                    }
                ],
            },
        )
        self.assertIsNone(regalos["imagen"])
        self.assertEqual(regalos["subcategorias"], [])

    def test_solo_destacadas_en_lista_plana(self):
        crear_categoria(
            nombre="Guirnaldas",
            padre=Categoria.objects.get(slug="luces"),
            orden=9,
            es_destacada=True,
        )
        respuesta = self.client.get(f"{API}/categorias/?destacadas=true")
        self.assertEqual([c["nombre"] for c in respuesta.json()], ["Luces", "Guirnaldas"])
        self.assertNotIn("subcategorias", respuesta.json()[0])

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
                    "precio_desde": "29.90",
                    "precio_anterior": "39.90",
                    "porcentaje_descuento": 25,
                    "tiene_varios_tamanos": False,
                    "variante_unica_id": self.esfera.variantes.get().pk,
                    "imagen_principal": {
                        "url": f"{URL_IMAGEN}/productos/esfera.png",
                        "texto_alternativo": "Esfera dorada",
                    },
                    "categoria": {"nombre": "Adornos", "slug": "adornos", "padre": None},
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

    def test_filtro_por_tamano_y_categoria_principal(self):
        complementos = crear_categoria(nombre="Complementos")
        casas = crear_categoria(nombre="Casas para villa", padre=complementos)
        for nombre, tamanos in (("Casa chica", 1), ("Casa grande", 3)):
            crear_producto(
                casas,
                nombre=nombre,
                variantes=[
                    {"nombre": f"Nro {n}", "precio": f"{40 + n * 20}.00"} for n in range(tamanos)
                ],
            )

        def nombres(query):
            return [
                p["nombre"] for p in self.client.get(f"{API}/productos/?{query}").json()["results"]
            ]

        self.assertEqual(nombres("categoria=complementos&tamano=nro-1"), ["Casa grande"])
        self.assertEqual(
            nombres("categoria=complementos&orden=precio_asc"), ["Casa chica", "Casa grande"]
        )
        self.assertEqual(self.client.get(f"{API}/productos/?tamano=Nro 1").status_code, 400)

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
        self.assertEqual(
            datos["variantes"],
            [
                {
                    "id": self.esfera.variantes.get().pk,
                    "nombre": "Único",
                    "slug": "unico",
                    "sku": "ESFERA-DORADA-UNICO",
                    "precio": "29.90",
                    "precio_anterior": "39.90",
                    "porcentaje_descuento": 25,
                    "alto_cm": None,
                    "ancho_cm": None,
                }
            ],
        )

    def test_detalle_con_variantes_activas_ordenadas(self):
        casa = crear_producto(
            crear_categoria(
                nombre="Casas para villa", padre=crear_categoria(nombre="Complementos")
            ),
            nombre="Casa colonial",
            variantes=[
                {
                    "nombre": "Nro 0",
                    "precio": "45.00",
                    "alto_cm": Decimal("12.5"),
                    "ancho_cm": Decimal("10"),
                },
                {"nombre": "Nro 1", "precio": "65.00", "precio_anterior": "80.00"},
                {"nombre": "Nro 2", "precio": "95.00", "activa": False},
            ],
        )

        datos = self.client.get(f"{API}/productos/{casa.slug}/").json()

        self.assertEqual((datos["precio_desde"], datos["tiene_varios_tamanos"]), ("45.00", True))
        self.assertIsNone(datos["variante_unica_id"])
        self.assertIsNone(datos["precio_anterior"])
        self.assertEqual(datos["porcentaje_descuento"], 19)
        self.assertEqual(
            datos["categoria"],
            {
                "nombre": "Casas para villa",
                "slug": "casas-para-villa",
                "padre": {"nombre": "Complementos", "slug": "complementos"},
            },
        )
        self.assertEqual([v["nombre"] for v in datos["variantes"]], ["Nro 0", "Nro 1"])
        self.assertEqual(
            (datos["variantes"][0]["alto_cm"], datos["variantes"][0]["ancho_cm"]), ("12.5", "10.0")
        )
        self.assertEqual(datos["variantes"][1]["porcentaje_descuento"], 19)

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
            f"{API}/productos/": 4,
            f"{API}/productos/?tamano=unico&orden=precio_asc": 5,
            f"{API}/productos/destacados/": 3,
            f"{API}/productos/esfera-dorada/": 3,
            f"{API}/productos/esfera-dorada/relacionados/": 6,
            f"{API}/categorias/": 2,
            f"{API}/categorias/?destacadas=true": 1,
            f"{API}/tamanos/": 1,
        }
        for url, esperadas in consultas.items():
            with self.subTest(url=url), self.assertNumQueries(esperadas):
                self.client.get(url)


class AccesoPublicoTests(TestCase):
    URLS = (
        f"{API}/categorias/",
        f"{API}/tamanos/",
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


class TamanosApiTests(TestCase):
    def test_lista_los_tamanos_disponibles(self):
        crear_producto(
            nombre="Casa",
            variantes=[{"nombre": "Nro 1"}, {"nombre": "Nro 0"}, {"nombre": "Nro 2"}],
        )
        crear_producto(nombre="Musgo")

        respuesta = self.client.get(f"{API}/tamanos/")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(
            respuesta.json(),
            [
                {"nombre": "Nro 0", "slug": "nro-0"},
                {"nombre": "Nro 1", "slug": "nro-1"},
                {"nombre": "Nro 2", "slug": "nro-2"},
            ],
        )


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
