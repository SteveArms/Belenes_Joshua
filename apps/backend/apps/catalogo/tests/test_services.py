from datetime import date, timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase

from apps.catalogo.services import (
    obtener_categorias_destacadas,
    obtener_producto_por_id,
    obtener_productos_destacados,
)
from apps.catalogo.tests.fabricas import crear_categoria, crear_imagen, crear_producto

HOY = date(2026, 12, 10)


class CategoriasDestacadasTests(TestCase):
    def test_solo_activas_y_destacadas_en_orden(self):
        crear_categoria(nombre="Luces", orden=2, es_destacada=True)
        crear_categoria(nombre="Árboles", orden=1, es_destacada=True)
        crear_categoria(nombre="Regalos", orden=0)
        crear_categoria(nombre="Inactiva", es_destacada=True, activa=False)

        nombres = [c.nombre for c in obtener_categorias_destacadas()]
        self.assertEqual(nombres, ["Árboles", "Luces"])

    def test_imagen_url(self):
        crear_categoria(es_destacada=True, imagen="catalogo/categorias/adornos.jpg")
        crear_categoria(nombre="Sin imagen", es_destacada=True)
        con, sin = obtener_categorias_destacadas()
        self.assertEqual(
            con.imagen_url,
            "https://res.cloudinary.com/nube-de-pruebas/image/upload/v1/catalogo/categorias/adornos.jpg",
        )
        self.assertIsNone(sin.imagen_url)


@mock.patch("apps.catalogo.services.timezone.localdate", return_value=HOY)
class ProductosDestacadosTests(TestCase):
    def setUp(self):
        self.categoria = crear_categoria()

    def destacado(self, nombre, **campos):
        return crear_producto(self.categoria, nombre=nombre, es_destacado=True, **campos)

    def test_filtra_inactivos_no_destacados_y_categoria_inactiva(self, _):
        self.destacado("Visible")
        self.destacado("Inactivo", activo=False)
        crear_producto(self.categoria, nombre="No destacado")
        crear_producto(
            crear_categoria(nombre="Oculta", activa=False),
            nombre="De categoría oculta",
            es_destacado=True,
        )

        nombres = [p.nombre for p in obtener_productos_destacados()]
        self.assertEqual(nombres, ["Visible"])

    def test_respeta_la_temporada(self, _):
        self.destacado("Sin fechas")
        self.destacado(
            "En temporada", disponible_desde=date(2026, 11, 1), disponible_hasta=date(2027, 1, 6)
        )
        self.destacado("Empieza hoy", disponible_desde=HOY)
        self.destacado("Termina hoy", disponible_hasta=HOY)
        self.destacado("Aún no empieza", disponible_desde=HOY + timedelta(days=1))
        self.destacado("Ya terminó", disponible_hasta=HOY - timedelta(days=1))

        nombres = {p.nombre for p in obtener_productos_destacados()}
        self.assertEqual(nombres, {"Sin fechas", "En temporada", "Empieza hoy", "Termina hoy"})

    def test_respeta_el_limite_y_devuelve_los_mas_recientes(self, _):
        for numero in range(10):
            self.destacado(f"Producto {numero}")
        productos = obtener_productos_destacados(limite=3)
        self.assertEqual([p.nombre for p in productos], ["Producto 9", "Producto 8", "Producto 7"])

    def test_no_hace_consultas_por_producto(self, _):
        for numero in range(5):
            crear_imagen(self.destacado(f"Producto {numero}"))
        with self.assertNumQueries(2):
            obtener_productos_destacados()


class ProductoPorIdTests(TestCase):
    def test_devuelve_none_si_no_existe(self):
        self.assertIsNone(obtener_producto_por_id(999_999))

    def test_devuelve_datos_con_descuento_e_imagen_principal(self):
        producto = crear_producto(precio=Decimal("15.00"), precio_anterior=Decimal("20.00"))
        crear_imagen(producto, nombre="secundaria.jpg", orden=0)
        crear_imagen(
            producto,
            nombre="principal.jpg",
            orden=5,
            es_principal=True,
            texto_alternativo="Vista frontal",
        )

        datos = obtener_producto_por_id(producto.pk)

        self.assertEqual(datos.precio, Decimal("15.00"))
        self.assertEqual(datos.porcentaje_descuento, 25)
        self.assertEqual(datos.categoria_slug, producto.categoria.slug)
        self.assertEqual(
            datos.imagen_principal.url,
            "https://res.cloudinary.com/nube-de-pruebas/image/upload/v1/catalogo/productos/principal.jpg",
        )
        self.assertEqual(datos.imagen_principal.texto_alternativo, "Vista frontal")
        self.assertTrue(datos.disponible)

    def test_sin_principal_usa_la_de_menor_orden(self):
        producto = crear_producto()
        crear_imagen(producto, nombre="segunda.jpg", orden=2)
        crear_imagen(producto, nombre="primera.jpg", orden=1)
        self.assertEqual(
            obtener_producto_por_id(producto.pk).imagen_principal.url,
            "https://res.cloudinary.com/nube-de-pruebas/image/upload/v1/catalogo/productos/primera.jpg",
        )

    def test_sin_imagenes_ni_descuento(self):
        datos = obtener_producto_por_id(crear_producto().pk)
        self.assertIsNone(datos.imagen_principal)
        self.assertIsNone(datos.porcentaje_descuento)

    @mock.patch("apps.catalogo.services.timezone.localdate", return_value=HOY)
    def test_marca_no_disponible_si_esta_fuera_de_temporada_o_inactivo(self, _):
        fuera = crear_producto(nombre="Fuera", disponible_hasta=HOY - timedelta(days=1))
        inactivo = crear_producto(nombre="Inactivo", activo=False)
        self.assertFalse(obtener_producto_por_id(fuera.pk).disponible)
        self.assertFalse(obtener_producto_por_id(inactivo.pk).disponible)
