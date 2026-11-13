from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.catalogo.tests.fabricas import crear_categoria, crear_imagen, crear_producto


class SlugTests(TestCase):
    def test_genera_slug_desde_el_nombre(self):
        categoria = crear_categoria(nombre="Árboles de Navidad")
        self.assertEqual(categoria.slug, "arboles-de-navidad")

    def test_slug_repetido_recibe_sufijo(self):
        categoria = crear_categoria()
        primero = crear_producto(categoria, nombre="Corona de pino")
        segundo = crear_producto(categoria, nombre="Corona de pino")
        self.assertEqual(primero.slug, "corona-de-pino")
        self.assertEqual(segundo.slug, "corona-de-pino-2")

    def test_respeta_slug_manual(self):
        producto = crear_producto(slug="esfera-especial")
        self.assertEqual(producto.slug, "esfera-especial")

    def test_no_cambia_el_slug_al_renombrar(self):
        producto = crear_producto()
        producto.nombre = "Otro nombre"
        producto.save()
        producto.refresh_from_db()
        self.assertEqual(producto.slug, "esfera-roja-8cm")


class RestriccionesProductoTests(TestCase):
    def test_precio_anterior_debe_ser_mayor(self):
        with self.assertRaises(IntegrityError):
            crear_producto(precio=Decimal("20.00"), precio_anterior=Decimal("15.00"))

    def test_precio_debe_ser_positivo(self):
        with self.assertRaises(IntegrityError):
            crear_producto(precio=Decimal("0"))

    def test_temporada_invertida_no_es_valida(self):
        producto = crear_producto()
        producto.disponible_desde = date(2026, 12, 31)
        producto.disponible_hasta = date(2026, 11, 1)
        with self.assertRaises(ValidationError):
            producto.full_clean()


class ImagenPrincipalTests(TestCase):
    def test_marcar_principal_desmarca_la_anterior(self):
        producto = crear_producto()
        anterior = crear_imagen(producto, es_principal=True)
        nueva = crear_imagen(producto, nombre="otra.jpg", es_principal=True)

        anterior.refresh_from_db()
        self.assertFalse(anterior.es_principal)
        self.assertTrue(nueva.es_principal)

    def test_no_afecta_imagenes_de_otro_producto(self):
        de_otro = crear_imagen(crear_producto(nombre="Otro"), es_principal=True)
        crear_imagen(crear_producto(), es_principal=True)
        de_otro.refresh_from_db()
        self.assertTrue(de_otro.es_principal)
