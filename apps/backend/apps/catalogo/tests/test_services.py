from datetime import date, timedelta
from decimal import Decimal
from unittest import mock

from django.test import TestCase

from apps.catalogo import services
from apps.catalogo.services import FiltrosProductos, PaginaInvalida
from apps.catalogo.tests.fabricas import (
    crear_categoria,
    crear_imagen,
    crear_producto,
    crear_variante,
)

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
        with self.assertNumQueries(4):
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

        self.assertEqual(datos.precio_desde, Decimal("15.00"))
        self.assertEqual(datos.precio_anterior, Decimal("20.00"))
        self.assertFalse(datos.tiene_varios_tamanos)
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


class JerarquiaCategoriasTests(TestCase):
    def setUp(self):
        self.pesebres = crear_categoria(nombre="Pesebres", orden=1, es_destacada=True)
        self.complementos = crear_categoria(nombre="Complementos", orden=2)
        self.arboles = crear_categoria(
            nombre="Árboles", padre=self.complementos, orden=1, es_destacada=True
        )
        self.casas = crear_categoria(nombre="Casas para villa", padre=self.complementos, orden=0)
        crear_categoria(nombre="Oculta", padre=self.complementos, activa=False)

    def test_arbol_con_principales_y_subcategorias_activas_en_orden(self):
        arbol = services.obtener_arbol_categorias()
        self.assertEqual([c.nombre for c in arbol], ["Pesebres", "Complementos"])
        self.assertEqual(arbol[0].subcategorias, ())
        self.assertEqual(
            [c.nombre for c in arbol[1].subcategorias], ["Casas para villa", "Árboles"]
        )

    def test_destacadas_pueden_ser_principales_o_subcategorias(self):
        nombres = [c.nombre for c in services.obtener_categorias(solo_destacadas=True)]
        self.assertCountEqual(nombres, ["Árboles", "Pesebres"])

    def test_subcategorias_de_una_principal_inactiva_no_aparecen(self):
        self.complementos.activa = False
        self.complementos.save()
        nombres = [c.nombre for c in services.obtener_categorias()]
        self.assertEqual(nombres, ["Pesebres"])
        self.assertEqual([c.nombre for c in services.obtener_arbol_categorias()], ["Pesebres"])

    def test_filtrar_por_principal_incluye_sus_subcategorias(self):
        crear_producto(self.pesebres, nombre="Pesebre andino")
        crear_producto(self.complementos, nombre="Musgo")
        crear_producto(self.arboles, nombre="Pino")
        crear_producto(self.casas, nombre="Casa colonial")

        def nombres(categoria):
            filtros = FiltrosProductos(categoria=categoria)
            return {p.nombre for p in services.listar_productos(filtros).productos}

        self.assertEqual(nombres("complementos"), {"Musgo", "Pino", "Casa colonial"})
        self.assertEqual(nombres("arboles"), {"Pino"})
        self.assertEqual(nombres("pesebres"), {"Pesebre andino"})

    def test_productos_de_una_principal_inactiva_no_son_visibles(self):
        pino = crear_producto(self.arboles, nombre="Pino")
        self.complementos.activa = False
        self.complementos.save()
        self.assertIsNone(services.obtener_producto_por_id(pino.pk))

    def test_el_producto_informa_su_categoria_padre(self):
        datos = services.obtener_producto_por_id(crear_producto(self.casas, nombre="Casa").pk)
        self.assertEqual(datos.categoria_padre.slug, "complementos")
        self.assertIsNone(
            services.obtener_producto_por_id(crear_producto(self.pesebres).pk).categoria_padre
        )


def _casa(categoria, nombre, precios, **campos):
    return crear_producto(
        categoria,
        nombre=nombre,
        variantes=[
            {"nombre": f"Nro {numero}", "precio": precio} for numero, precio in enumerate(precios)
        ],
        **campos,
    )


class VariantesTests(TestCase):
    def setUp(self):
        self.categoria = crear_categoria(nombre="Casas para villa")

    def test_precio_desde_y_varios_tamanos(self):
        casa = _casa(self.categoria, "Casa colonial", ["60.00", "45.00", "90.00"])
        crear_variante(casa, nombre="Nro 9", precio="10.00", activa=False)

        datos = services.obtener_producto_por_id(casa.pk)

        self.assertEqual(datos.precio_desde, Decimal("45.00"))
        self.assertTrue(datos.tiene_varios_tamanos)
        self.assertIsNone(datos.precio_anterior)

    def test_con_una_sola_variante_activa_no_tiene_varios_tamanos(self):
        casa = _casa(self.categoria, "Casa", ["30.00", "50.00"])
        casa.variantes.filter(nombre="Nro 1").update(activa=False)
        datos = services.obtener_producto_por_id(casa.pk)
        self.assertFalse(datos.tiene_varios_tamanos)
        self.assertEqual(datos.precio_desde, Decimal("30.00"))

    def test_el_descuento_es_el_mayor_entre_variantes(self):
        casa = crear_producto(
            self.categoria,
            nombre="Casa",
            variantes=[
                {"nombre": "Nro 0", "precio": "90.00", "precio_anterior": "100.00"},
                {"nombre": "Nro 1", "precio": "150.00", "precio_anterior": "200.00"},
                {"nombre": "Nro 2", "precio": "250.00"},
            ],
        )
        self.assertEqual(services.obtener_producto_por_id(casa.pk).porcentaje_descuento, 25)

    def test_las_variantes_inactivas_no_aparecen_en_el_detalle(self):
        casa = _casa(self.categoria, "Casa", ["30.00", "50.00", "70.00"])
        casa.variantes.filter(nombre="Nro 1").update(activa=False)
        casa.variantes.filter(nombre="Nro 2").update(orden=0)
        casa.variantes.filter(nombre="Nro 0").update(orden=5)

        datos = services.obtener_producto_por_slug(casa.slug)

        self.assertEqual([v.nombre for v in datos.variantes], ["Nro 2", "Nro 0"])
        self.assertEqual(datos.variantes[0].slug, "nro-2")

    def test_un_producto_sin_variantes_activas_no_aparece(self):
        sin_variantes = crear_producto(self.categoria, nombre="Sin variantes", variantes=[])
        inactivas = _casa(self.categoria, "Inactivas", ["30.00"], es_destacado=True)
        inactivas.variantes.update(activa=False)
        crear_producto(self.categoria, nombre="Visible", es_destacado=True)

        self.assertEqual([p.nombre for p in services.listar_productos().productos], ["Visible"])
        self.assertEqual([p.nombre for p in services.obtener_productos_destacados()], ["Visible"])
        for oculto in (sin_variantes, inactivas):
            with self.subTest(producto=oculto.nombre):
                self.assertIsNone(services.obtener_producto_por_slug(oculto.slug))

    def test_filtro_por_tamano(self):
        _casa(self.categoria, "Casa chica", ["30.00"])
        _casa(self.categoria, "Casa mediana", ["40.00", "55.00"])
        grande = _casa(self.categoria, "Casa grande", ["50.00", "65.00", "80.00"])
        grande.variantes.filter(nombre="Nro 1").update(activa=False)

        def nombres(**filtros):
            filtros = FiltrosProductos(orden="nombre", **filtros)
            return [p.nombre for p in services.listar_productos(filtros).productos]

        self.assertEqual(nombres(tamano="nro-1"), ["Casa mediana"])
        self.assertEqual(nombres(tamano="nro-2"), ["Casa grande"])
        self.assertEqual(nombres(tamano="nro-7"), [])
        self.assertEqual(nombres(tamano="nro-1", precio_max=Decimal("50.00")), [])

    def test_ordena_por_el_precio_minimo_de_las_variantes_activas(self):
        _casa(self.categoria, "Desde 40", ["90.00", "40.00"])
        _casa(self.categoria, "Desde 35", ["35.00", "200.00"])
        barata_inactiva = _casa(self.categoria, "Desde 50", ["5.00", "50.00"])
        barata_inactiva.variantes.filter(nombre="Nro 0").update(activa=False)

        def nombres(orden):
            filtros = FiltrosProductos(orden=orden)
            return [p.nombre for p in services.listar_productos(filtros).productos]

        self.assertEqual(nombres("precio_asc"), ["Desde 35", "Desde 40", "Desde 50"])
        self.assertEqual(nombres("precio_desc"), ["Desde 50", "Desde 40", "Desde 35"])

    def test_rango_de_precio_basta_con_una_variante(self):
        _casa(self.categoria, "Casa", ["30.00", "120.00"])
        filtros = FiltrosProductos(precio_min=Decimal("100"), precio_max=Decimal("150"))
        self.assertEqual(services.listar_productos(filtros).total, 1)

    def test_tamanos_disponibles_en_orden_natural_y_sin_unico(self):
        _casa(self.categoria, "Casa", ["10.00", "20.00", "30.00"])
        crear_producto(
            self.categoria,
            nombre="Gigante",
            variantes=[{"nombre": "Nro 10"}, {"nombre": "Nro 3", "activa": False}],
        )
        crear_producto(self.categoria, nombre="Musgo")
        crear_producto(
            self.categoria, nombre="Inactivo", activo=False, variantes=[{"nombre": "Nro 5"}]
        )

        tamanos = services.obtener_tamanos_disponibles()

        self.assertEqual([t.nombre for t in tamanos], ["Nro 0", "Nro 1", "Nro 2", "Nro 10"])
        self.assertEqual(tamanos[0].slug, "nro-0")

    def test_obtener_variante_por_id(self):
        casa = _casa(self.categoria, "Casa colonial", ["30.00", "45.00"])
        nro_1 = casa.variantes.get(nombre="Nro 1")

        variante = services.obtener_variante_por_id(nro_1.pk)

        self.assertEqual(
            (variante.nombre, variante.precio, variante.producto_id, variante.producto_slug),
            ("Nro 1", Decimal("45.00"), casa.pk, "casa-colonial"),
        )
        self.assertEqual(variante.sku, "CASA-COLONIAL-NRO-1")
        self.assertIsNone(services.obtener_variante_por_id(999_999))

    def test_obtener_variante_por_id_ignora_inactivas_y_productos_ocultos(self):
        casa = _casa(self.categoria, "Casa", ["30.00", "45.00"])
        inactiva = casa.variantes.get(nombre="Nro 1")
        inactiva.activa = False
        inactiva.save()
        oculta = _casa(self.categoria, "Oculta", ["30.00"], activo=False).variantes.get()

        self.assertIsNone(services.obtener_variante_por_id(inactiva.pk))
        self.assertIsNone(services.obtener_variante_por_id(oculta.pk))


class VariantesParaAdministracionTests(TestCase):
    def setUp(self):
        categoria = crear_categoria(nombre="Casas para villa")
        self.casa = _casa(categoria, "Casa colonial", ["30.00", "45.00"])
        self.oculta = _casa(categoria, "Molino retirado", ["20.00"], activo=False)
        self.nro_1 = self.casa.variantes.get(nombre="Nro 1")
        self.nro_1.activa = False
        self.nro_1.save()

    def test_obtener_variantes_por_ids_incluye_inactivas_en_una_consulta(self):
        ids = [self.nro_1.pk, self.oculta.variantes.get().pk, 999_999]

        with self.assertNumQueries(1):
            variantes = services.obtener_variantes_por_ids(ids)

        self.assertEqual(set(variantes), set(ids[:2]))
        self.assertEqual(
            (variantes[self.nro_1.pk].producto_nombre, variantes[self.nro_1.pk].nombre),
            ("Casa colonial", "Nro 1"),
        )
        self.assertEqual(services.obtener_variantes_por_ids([]), {})

    def test_obtener_variantes_por_slug_producto(self):
        with self.assertNumQueries(1):
            variantes = services.obtener_variantes_por_slug_producto(
                ["casa-colonial", "molino-retirado", "no-existe"]
            )
        self.assertEqual(set(variantes), {"casa-colonial", "molino-retirado"})
        self.assertEqual([v.nombre for v in variantes["casa-colonial"]], ["Nro 0", "Nro 1"])

    def test_obtener_ids_variantes_activas_por_producto(self):
        nro_0 = self.casa.variantes.get(nombre="Nro 0")
        with self.assertNumQueries(1):
            ids = services.obtener_ids_variantes_activas([self.casa.pk, self.oculta.pk, 999_999])
        self.assertEqual(
            ids,
            {
                self.casa.pk: [nro_0.pk],
                self.oculta.pk: [self.oculta.variantes.get().pk],
                999_999: [],
            },
        )

    def test_obtener_ids_variantes_disponibles_excluye_inactivas_y_ocultas(self):
        nro_0 = self.casa.variantes.get(nombre="Nro 0")
        ids = [nro_0.pk, self.nro_1.pk, self.oculta.variantes.get().pk, 999_999]

        with self.assertNumQueries(1):
            disponibles = services.obtener_ids_variantes_disponibles(ids)

        self.assertEqual(disponibles, {nro_0.pk})

    def test_obtener_imagenes_principales_en_una_consulta(self):
        crear_imagen(self.casa, "casa-lateral.jpg", orden=0)
        crear_imagen(self.casa, "casa-frente.jpg", orden=1, es_principal=True)
        crear_imagen(self.oculta, "molino.jpg", orden=2, texto_alternativo="Molino de piedra")
        crear_imagen(self.oculta, "molino-detalle.jpg", orden=3)

        with self.assertNumQueries(1):
            imagenes = services.obtener_imagenes_principales(
                [self.casa.pk, self.oculta.pk, 999_999]
            )

        self.assertEqual(set(imagenes), {self.casa.pk, self.oculta.pk})
        self.assertEqual(imagenes[self.casa.pk].url, f"{URL}/productos/casa-frente.jpg")
        self.assertEqual(imagenes[self.oculta.pk].texto_alternativo, "Molino de piedra")

    def test_buscar_ids_variantes_por_sku_producto_o_tamano(self):
        todas = set(self.casa.variantes.values_list("pk", flat=True))
        self.assertEqual(set(services.buscar_ids_variantes("colonial-nro-1")), {self.nro_1.pk})
        self.assertEqual(set(services.buscar_ids_variantes("casa COLONIAL")), todas)
        self.assertIn(self.oculta.variantes.get().pk, services.buscar_ids_variantes("molino"))
        self.assertEqual(services.buscar_ids_variantes("   "), [])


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
