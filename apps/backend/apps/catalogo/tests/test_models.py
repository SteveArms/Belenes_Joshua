from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from apps.catalogo.models import Categoria
from apps.catalogo.tests.fabricas import (
    crear_categoria,
    crear_producto,
    crear_variante,
)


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


class RestriccionesVarianteTests(TestCase):
    def test_precio_anterior_debe_ser_mayor(self):
        with self.assertRaises(IntegrityError):
            crear_producto(precio=Decimal("20.00"), precio_anterior=Decimal("15.00"))

    def test_precio_debe_ser_positivo(self):
        with self.assertRaises(IntegrityError):
            crear_producto(precio=Decimal("0"))

    def test_nombre_unico_por_producto(self):
        producto = crear_producto()
        with self.assertRaises(IntegrityError):
            crear_variante(producto, nombre="Único")


class SkuTests(TestCase):
    def test_genera_sku_desde_producto_y_tamano(self):
        producto = crear_producto(nombre="Casa colonial", variantes=[{"nombre": "Nro 1"}])
        self.assertEqual(producto.variantes.get().sku, "CASA-COLONIAL-NRO-1")

    def test_sku_repetido_recibe_sufijo(self):
        crear_variante(crear_producto(nombre="Otro", variantes=[]), nombre="A", sku="CASA-NRO-0")
        producto = crear_producto(nombre="Casa", variantes=[{"nombre": "Nro 0"}])
        self.assertEqual(producto.variantes.get().sku, "CASA-NRO-0-2")

    def test_respeta_sku_manual(self):
        producto = crear_producto(variantes=[{"sku": "MANUAL-1"}])
        self.assertEqual(producto.variantes.get().sku, "MANUAL-1")


class JerarquiaCategoriasTests(TestCase):
    def setUp(self):
        self.complementos = crear_categoria(nombre="Complementos")
        self.arboles = crear_categoria(nombre="Árboles", padre=self.complementos)

    def test_subcategoria_de_una_principal_es_valida(self):
        self.arboles.full_clean()
        self.assertEqual(str(self.arboles), "Complementos › Árboles")

    def test_no_admite_un_tercer_nivel(self):
        nieta = Categoria(nombre="Pinos", padre=self.arboles)
        with self.assertRaisesMessage(ValidationError, "dos niveles"):
            nieta.full_clean()

    def test_una_categoria_con_hijas_no_puede_tener_padre(self):
        self.complementos.padre = crear_categoria(nombre="Pesebres")
        with self.assertRaisesMessage(ValidationError, "subcategorías"):
            self.complementos.full_clean()

    def test_no_puede_ser_su_propio_padre(self):
        self.complementos.padre = self.complementos
        with self.assertRaisesMessage(ValidationError, "propio padre"):
            self.complementos.full_clean()


class TemporadaTests(TestCase):
    def test_temporada_invertida_no_es_valida(self):
        producto = crear_producto()
        producto.disponible_desde = date(2026, 12, 31)
        producto.disponible_hasta = date(2026, 11, 1)
        with self.assertRaises(ValidationError):
            producto.full_clean()


class ImagenProductoTests(TestCase):
    def test_con_imagen_exige_texto_alternativo(self):
        producto = crear_producto()
        producto.imagen = "catalogo/productos/esfera.jpg"
        producto.texto_alternativo = "   "
        with self.assertRaises(ValidationError) as contexto:
            producto.full_clean()
        self.assertIn("texto_alternativo", contexto.exception.message_dict)

    def test_sin_imagen_no_exige_texto_alternativo(self):
        crear_producto().full_clean()

    def test_limpia_los_espacios_del_texto_alternativo(self):
        producto = crear_producto()
        producto.imagen = "catalogo/productos/esfera.jpg"
        producto.texto_alternativo = "  Esfera roja  "
        producto.full_clean()
        self.assertEqual(producto.texto_alternativo, "Esfera roja")
