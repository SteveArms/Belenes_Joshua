from datetime import date, timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase

from apps.catalogo import services
from apps.catalogo.services import FiltrosProductos, PaginaInvalida
from apps.catalogo.tests.fabricas import crear_categoria, crear_imagen, crear_producto

HOY = date(2026, 12, 10)
URL = "https://res.cloudinary.com/nube-de-pruebas/image/upload/f_auto,q_auto/v1/catalogo"


class CategoriasTests(TestCase):
    def setUp(self):
        crear_categoria(nombre="Luces", orden=2, es_destacada=True)
        crear_categoria(nombre="Árboles", orden=1, es_destacada=True)
        crear_categoria(nombre="Regalos", orden=0)
        crear_categoria(nombre="Inactiva", es_destacada=True, activa=False)

    def test_todas_las_activas_en_orden(self):
        nombres = [c.nombre for c in services.obtener_categorias()]
        self.assertEqual(nombres, ["Regalos", "Árboles", "Luces"])

    def test_solo_destacadas(self):
        nombres = [c.nombre for c in services.obtener_categorias(solo_destacadas=True)]
        self.assertEqual(nombres, ["Árboles", "Luces"])

    def test_imagen_optimizada_o_none(self):
        crear_categoria(nombre="Adornos", orden=9, imagen="catalogo/categorias/adornos.jpg")
        *_, adornos = services.obtener_categorias()
        self.assertEqual(adornos.imagen_url, f"{URL}/categorias/adornos.jpg")
        self.assertIsNone(services.obtener_categorias()[0].imagen_url)


@mock.patch("apps.catalogo.services.timezone.localdate", return_value=HOY)
class VisibilidadTests(TestCase):
    def test_todas_las_funciones_ocultan_inactivos_y_fuera_de_temporada(self, _):
        categoria = crear_categoria()
        visible = crear_producto(categoria, nombre="Visible", es_destacado=True)
        ocultos = [
            crear_producto(categoria, nombre="Inactivo", activo=False, es_destacado=True),
            crear_producto(
                categoria, nombre="Pasado", disponible_hasta=HOY - timedelta(1), es_destacado=True
            ),
            crear_producto(
                categoria, nombre="Futuro", disponible_desde=HOY + timedelta(1), es_destacado=True
            ),
            crear_producto(
                crear_categoria(nombre="Oculta", activa=False),
                nombre="De oculta",
                es_destacado=True,
            ),
        ]

        self.assertEqual([p.id for p in services.obtener_productos_destacados()], [visible.pk])
        self.assertEqual([p.id for p in services.listar_productos().productos], [visible.pk])
        for oculto in ocultos:
            with self.subTest(producto=oculto.nombre):
                self.assertIsNone(services.obtener_producto_por_id(oculto.pk))
                self.assertIsNone(services.obtener_producto_por_slug(oculto.slug))

    def test_la_temporada_incluye_sus_extremos(self, _):
        crear_producto(nombre="Empieza hoy", disponible_desde=HOY)
        crear_producto(nombre="Termina hoy", disponible_hasta=HOY)
        crear_producto(
            nombre="En rango", disponible_desde=date(2026, 11, 1), disponible_hasta=date(2027, 1, 6)
        )
        nombres = {p.nombre for p in services.listar_productos().productos}
        self.assertEqual(nombres, {"Empieza hoy", "Termina hoy", "En rango"})


class DestacadosTests(TestCase):
    def test_respeta_el_limite_y_devuelve_los_mas_recientes(self):
        categoria = crear_categoria()
        for numero in range(10):
            crear_producto(categoria, nombre=f"Producto {numero}", es_destacado=True)
        crear_producto(categoria, nombre="No destacado")
        productos = services.obtener_productos_destacados(limite=3)
        self.assertEqual([p.nombre for p in productos], ["Producto 9", "Producto 8", "Producto 7"])


class ListarProductosTests(TestCase):
    def setUp(self):
        self.luces = crear_categoria(nombre="Luces")
        adornos = crear_categoria(nombre="Adornos")
        crear_producto(self.luces, nombre="Guirnalda LED", precio=Decimal("45.00"))
        crear_producto(
            self.luces,
            nombre="Estrella",
            precio=Decimal("30.00"),
            precio_anterior=Decimal("40.00"),
            descripcion="Luz cálida para la punta del árbol",
        )
        crear_producto(adornos, nombre="Ángel de tela", precio=Decimal("12.50"))
        crear_producto(adornos, nombre="Bola roja", precio=Decimal("8.00"))

    def nombres(self, **filtros):
        return [p.nombre for p in services.listar_productos(FiltrosProductos(**filtros)).productos]

    def test_por_categoria(self):
        self.assertEqual(set(self.nombres(categoria="luces")), {"Guirnalda LED", "Estrella"})
        self.assertEqual(self.nombres(categoria="no-existe"), [])

    def test_por_rango_de_precio_con_extremos(self):
        resultado = self.nombres(precio_min=Decimal("12.50"), precio_max=Decimal("30.00"))
        self.assertEqual(set(resultado), {"Estrella", "Ángel de tela"})

    def test_busqueda_en_nombre_y_descripcion_sin_mayusculas(self):
        self.assertEqual(self.nombres(busqueda="guirnalda"), ["Guirnalda LED"])
        self.assertEqual(self.nombres(busqueda="ÁRBOL"), ["Estrella"])

    def test_solo_con_descuento(self):
        self.assertEqual(self.nombres(con_descuento=True), ["Estrella"])

    def test_ordenes(self):
        self.assertEqual(
            self.nombres(orden="precio_asc"),
            ["Bola roja", "Ángel de tela", "Estrella", "Guirnalda LED"],
        )
        self.assertEqual(self.nombres(orden="precio_desc")[0], "Guirnalda LED")
        self.assertEqual(self.nombres(orden="recientes")[0], "Bola roja")
        self.assertEqual(self.nombres(orden="nombre")[0], "Bola roja")

    def test_paginacion(self):
        for numero in range(10):
            crear_producto(self.luces, nombre=f"Extra {numero}")

        primera = services.listar_productos(pagina=1)
        segunda = services.listar_productos(pagina=2)

        self.assertEqual((primera.total, primera.total_paginas), (14, 2))
        self.assertEqual(len(primera.productos), 12)
        self.assertEqual(len(segunda.productos), 2)
        with self.assertRaises(PaginaInvalida):
            services.listar_productos(pagina=3)

    def test_sin_resultados_devuelve_una_pagina_vacia(self):
        resultado = services.listar_productos(FiltrosProductos(busqueda="inexistente"))
        self.assertEqual(
            (resultado.total, resultado.total_paginas, resultado.productos), (0, 1, [])
        )

    def test_consultas_constantes(self):
        for producto in self.luces.productos.all():
            crear_imagen(producto)
            crear_imagen(producto, nombre="otra.jpg")
        with self.assertNumQueries(3):
            services.listar_productos()


class ProductoTests(TestCase):
    def setUp(self):
        self.producto = crear_producto(
            nombre="Esfera dorada", precio=Decimal("15.00"), precio_anterior=Decimal("20.00")
        )
        crear_imagen(self.producto, nombre="secundaria.jpg", orden=0)
        crear_imagen(
            self.producto,
            nombre="principal.jpg",
            orden=5,
            es_principal=True,
            texto_alternativo="Vista frontal",
        )

    def test_por_id_y_por_slug_devuelven_lo_mismo(self):
        self.assertEqual(
            services.obtener_producto_por_id(self.producto.pk),
            services.obtener_producto_por_slug("esfera-dorada"),
        )
        self.assertIsNone(services.obtener_producto_por_id(999_999))
        self.assertIsNone(services.obtener_producto_por_slug("no-existe"))

    def test_datos_con_descuento_e_imagenes_ordenadas(self):
        datos = services.obtener_producto_por_slug("esfera-dorada")

        self.assertEqual(datos.precio, Decimal("15.00"))
        self.assertEqual(datos.porcentaje_descuento, 25)
        self.assertEqual(
            [imagen.url for imagen in datos.imagenes],
            [f"{URL}/productos/principal.jpg", f"{URL}/productos/secundaria.jpg"],
        )
        self.assertEqual(datos.imagen_principal.texto_alternativo, "Vista frontal")

    def test_sin_principal_usa_la_de_menor_orden(self):
        producto = crear_producto(nombre="Otro")
        crear_imagen(producto, nombre="segunda.jpg", orden=2)
        crear_imagen(producto, nombre="primera.jpg", orden=1)
        self.assertEqual(
            services.obtener_producto_por_id(producto.pk).imagen_principal.url,
            f"{URL}/productos/primera.jpg",
        )

    def test_sin_imagenes_ni_descuento(self):
        datos = services.obtener_producto_por_id(crear_producto(nombre="Simple").pk)
        self.assertIsNone(datos.imagen_principal)
        self.assertIsNone(datos.porcentaje_descuento)


class RelacionadosTests(TestCase):
    def test_misma_categoria_sin_el_propio_producto_y_con_limite(self):
        categoria = crear_categoria(nombre="Pesebres")
        base = crear_producto(categoria, nombre="Base")
        for numero in range(5):
            crear_producto(categoria, nombre=f"Hermano {numero}")
        crear_producto(categoria, nombre="Destacado", es_destacado=True)
        crear_producto(categoria, nombre="Inactivo", activo=False)
        crear_producto(nombre="De otra categoría")

        datos = services.obtener_producto_por_id(base.pk)
        nombres = [p.nombre for p in services.obtener_productos_relacionados(datos)]

        self.assertEqual(nombres, ["Destacado", "Hermano 4", "Hermano 3", "Hermano 2"])
