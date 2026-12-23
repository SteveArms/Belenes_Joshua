from decimal import Decimal
from unittest import mock

from cloudinary import CloudinaryResource
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from apps.auditoria.models import RegistroAuditoria
from apps.catalogo.models import Producto, VarianteProducto
from apps.catalogo.tests.fabricas import (
    crear_categoria,
    crear_imagen,
    crear_producto,
    crear_variante,
)
from apps.inventario import services as inventario
from apps.panel.tests.utilidades import ROLES, cliente_api, crear_personal

BASE = "/api/panel/catalogo/"
PRODUCTOS = f"{BASE}productos/"
SUBIDA = "apps.catalogo.services.cloudinary.uploader.upload_resource"
BORRADO = "apps.catalogo.services.cloudinary.uploader.destroy"


def imagen_falsa(nombre="foto.jpg", tamano=1024):
    return SimpleUploadedFile(nombre, b"x" * tamano, content_type="image/jpeg")


def recurso(public_id="belenes-joshua/productos/abc123"):
    return CloudinaryResource(
        public_id, format="jpg", version="1", type="upload", resource_type="image"
    )


class _Base(TestCase):
    def setUp(self):
        self.principal = crear_categoria("Complementos")
        self.sub = crear_categoria("Casas para villa", padre=self.principal)
        self.personal = crear_personal("catalogo")
        self.api = cliente_api(self.personal)

    def auditados(self, **filtros):
        return RegistroAuditoria.objects.filter(modulo="catalogo", **filtros).order_by("pk")


class PermisosCatalogoTests(_Base):
    def test_solo_catalogo_y_administrador(self):
        producto = crear_producto(categoria=self.sub)
        rutas = [
            ("get", f"{BASE}categorias/"),
            ("post", f"{BASE}categorias/"),
            ("get", PRODUCTOS),
            ("post", PRODUCTOS),
            ("patch", f"{PRODUCTOS}{producto.pk}/"),
            ("post", f"{PRODUCTOS}{producto.pk}/variantes/"),
            ("post", f"{PRODUCTOS}{producto.pk}/imagen/"),
        ]
        rutas.append(("get", f"{PRODUCTOS}resumen/"))
        for rol in ROLES:
            usuario = self.personal if rol == "catalogo" else crear_personal(rol)
            for metodo, ruta in rutas:
                with self.subTest(rol=rol, metodo=metodo, ruta=ruta):
                    respuesta = getattr(cliente_api(usuario), metodo)(ruta, {}, format="json")
                    # El Encargado de inventario solo lee.
                    puede = rol in ("catalogo", "administrador") or (
                        rol == "inventario" and metodo == "get"
                    )
                    if puede:
                        self.assertNotIn(respuesta.status_code, (401, 403))
                    else:
                        self.assertEqual(respuesta.status_code, 403)

    def test_el_encargado_de_inventario_no_puede_editar(self):
        producto = crear_producto(categoria=self.sub, nombre="Casa colonial")
        api = cliente_api(crear_personal("inventario"))
        respuesta = api.patch(f"{PRODUCTOS}{producto.pk}/", {"nombre": "Otro"}, format="json")
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(respuesta.json()["error"], "sin_permiso")
        producto.refresh_from_db()
        self.assertEqual(producto.nombre, "Casa colonial")

    def test_no_se_borran_productos(self):
        producto = crear_producto(categoria=self.sub)
        self.assertEqual(self.api.delete(f"{PRODUCTOS}{producto.pk}/").status_code, 405)
        self.assertTrue(Producto.objects.filter(pk=producto.pk).exists())


class CategoriasTests(_Base):
    def test_listar_incluye_inactivas_y_subcategorias(self):
        crear_categoria("Pesebres", activa=False)
        cuerpo = self.api.get(f"{BASE}categorias/").json()
        nombres = {c["nombre"]: c for c in cuerpo}
        self.assertFalse(nombres["Pesebres"]["activa"])
        self.assertEqual(
            [s["nombre"] for s in nombres["Complementos"]["subcategorias"]], ["Casas para villa"]
        )

    def test_crear_editar_y_desactivar_con_auditoria(self):
        respuesta = self.api.post(
            f"{BASE}categorias/",
            {"nombre": "Palmeras", "padre_id": self.principal.pk},
            format="json",
        )
        self.assertEqual(respuesta.status_code, 201)
        categoria_id = respuesta.json()["id"]
        self.api.patch(f"{BASE}categorias/{categoria_id}/", {"activa": False}, format="json")
        self.assertEqual(
            [r.accion for r in self.auditados(objeto_tipo="categoria")], ["crear", "desactivar"]
        )
        registro = self.auditados(accion="desactivar").get()
        self.assertEqual(
            (registro.datos_antes["activa"], registro.datos_despues["activa"]), (True, False)
        )

    def test_solo_dos_niveles(self):
        respuesta = self.api.post(
            f"{BASE}categorias/", {"nombre": "Nietos", "padre_id": self.sub.pk}, format="json"
        )
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("padre_id", respuesta.json()["campos"])

    def test_padre_inexistente_y_nombre_repetido(self):
        respuesta = self.api.post(
            f"{BASE}categorias/", {"nombre": "Otra", "padre_id": 99999}, format="json"
        )
        self.assertEqual(
            respuesta.json()["campos"], {"padre_id": ["La categoría padre no existe."]}
        )
        respuesta = self.api.post(f"{BASE}categorias/", {"nombre": "Complementos"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn("nombre", respuesta.json()["campos"])


class ProductosTests(_Base):
    def crear(self, **extra):
        datos = {
            "nombre": "Casa colonial",
            "categoria_id": self.sub.pk,
            "variantes": [
                {"nombre": "Nro 1", "precio": "45.00"},
                {"nombre": "Nro 2", "precio": "60.00"},
            ],
            **extra,
        }
        return self.api.post(PRODUCTOS, datos, format="json")

    def test_crear_con_variantes_crea_stock_y_auditoria(self):
        respuesta = self.crear()
        self.assertEqual(respuesta.status_code, 201)
        cuerpo = respuesta.json()
        self.assertEqual(cuerpo["categoria_ruta"], "Complementos › Casas para villa")
        self.assertEqual(
            [v["sku"] for v in cuerpo["variantes"]], ["CASA-COLONIAL-NRO-1", "CASA-COLONIAL-NRO-2"]
        )
        for variante in cuerpo["variantes"]:
            self.assertEqual(inventario.obtener_stock(variante["id"]), 0)
            self.assertEqual(variante["stock"], 0)
        registro = self.auditados(accion="crear", objeto_tipo="producto").get()
        self.assertEqual(registro.usuario_id, self.personal.pk)
        self.assertEqual(len(registro.datos_despues["variantes"]), 2)
        self.assertEqual(registro.datos_despues["variantes"][0]["precio"], "45.00")

    def test_no_se_crea_un_producto_activo_sin_variantes(self):
        for variantes in ([], [{"nombre": "Único", "precio": "10.00", "activa": False}]):
            with self.subTest(variantes=variantes):
                respuesta = self.crear(variantes=variantes)
                self.assertEqual(respuesta.status_code, 409)
                self.assertEqual(respuesta.json()["error"], "sin_variante_activa")
        self.assertFalse(Producto.objects.exists())
        self.assertFalse(RegistroAuditoria.objects.filter(modulo="catalogo").exists())

    def test_se_puede_crear_inactivo_sin_variantes(self):
        respuesta = self.crear(variantes=[], activo=False)
        self.assertEqual(respuesta.status_code, 201)

    def test_no_se_activa_un_producto_sin_variantes_activas(self):
        producto_id = self.crear(variantes=[], activo=False).json()["id"]
        respuesta = self.api.patch(f"{PRODUCTOS}{producto_id}/", {"activo": True}, format="json")
        self.assertEqual(respuesta.json()["error"], "sin_variante_activa")
        self.assertFalse(Producto.objects.get(pk=producto_id).activo)

    def test_validaciones(self):
        respuesta = self.crear(categoria_id=99999)
        self.assertEqual(respuesta.json()["campos"], {"categoria_id": ["La categoría no existe."]})
        respuesta = self.crear(disponible_desde="2026-12-31", disponible_hasta="2026-11-01")
        self.assertEqual(respuesta.status_code, 400)
        respuesta = self.crear(
            variantes=[{"nombre": "Nro 1", "precio": "50.00", "precio_anterior": "40.00"}]
        )
        self.assertEqual(respuesta.status_code, 400)
        respuesta = self.crear(
            variantes=[{"nombre": "Nro 1", "precio": "10.00"}, {"nombre": "Nro 2", "precio": "0"}]
        )
        self.assertIn("variantes.1.precio", respuesta.json()["campos"])
        self.assertFalse(Producto.objects.exists())

    def test_editar_destacar_y_desactivar(self):
        producto_id = self.crear().json()["id"]
        url = f"{PRODUCTOS}{producto_id}/"
        self.api.patch(url, {"es_destacado": True}, format="json")
        self.api.patch(url, {"activo": False}, format="json")
        self.api.patch(url, {"activo": False}, format="json")
        self.assertEqual(
            [r.accion for r in self.auditados(objeto_tipo="producto")],
            ["crear", "actualizar", "desactivar"],
        )
        destacado = self.auditados(accion="actualizar").get()
        self.assertEqual(destacado.datos_antes["es_destacado"], False)
        self.assertEqual(destacado.datos_despues["es_destacado"], True)


class ListadoProductosTests(_Base):
    def setUp(self):
        super().setUp()
        self.casa = crear_producto(
            categoria=self.sub,
            nombre="Casa colonial",
            es_destacado=True,
            variantes=[
                {"nombre": "Nro 1", "precio": "45.00"},
                {"nombre": "Nro 2", "precio": "80.00"},
            ],
        )
        self.pesebre = crear_producto(
            categoria=crear_categoria("Pesebres"),
            nombre="Pesebre andino",
            activo=False,
            variantes=[{"nombre": "Único", "precio": "120.00"}],
        )
        crear_imagen(self.casa)
        for variante in self.casa.variantes.all():
            inventario.ajustar_stock(variante.pk, 4, "Carga")

    def ids(self, **filtros):
        return [p["id"] for p in self.api.get(PRODUCTOS, filtros).json()["results"]]

    def test_datos_por_producto(self):
        fila = next(p for p in self.api.get(PRODUCTOS).json()["results"] if p["id"] == self.casa.pk)
        self.assertEqual(fila["categoria_ruta"], "Complementos › Casas para villa")
        self.assertEqual((fila["precio_min"], fila["precio_max"]), ("45.00", "80.00"))
        self.assertEqual(fila["cantidad_tamanos"], 2)
        self.assertEqual(fila["stock_total"], 8)
        self.assertEqual(fila["sku"], "CASA-COLONIAL-NRO-1")
        self.assertEqual(fila["estado_stock"], "ok")
        pesebre = next(
            p for p in self.api.get(PRODUCTOS).json()["results"] if p["id"] == self.pesebre.pk
        )
        self.assertEqual(pesebre["estado_stock"], "agotado")
        self.assertIn("res.cloudinary.com", fila["miniatura_url"])

    def test_stock_total_en_una_sola_consulta_a_inventario(self):
        with mock.patch(
            "apps.catalogo.services.inventario.obtener_resumen_stock",
            wraps=inventario.obtener_resumen_stock,
        ) as consulta:
            self.api.get(PRODUCTOS)
        self.assertEqual(consulta.call_count, 1)

    def test_filtros(self):
        self.assertEqual(self.ids(q="colonial"), [self.casa.pk])
        self.assertEqual(self.ids(q="CASA-COLONIAL-NRO-2"), [self.casa.pk])
        self.assertEqual(self.ids(categoria=self.principal.pk), [self.casa.pk])
        self.assertEqual(self.ids(activo="false"), [self.pesebre.pk])
        self.assertEqual(self.ids(destacado="true"), [self.casa.pk])
        self.assertEqual(self.ids(sin_stock="true"), [self.pesebre.pk])
        self.assertEqual(self.ids(sin_stock="false"), [self.casa.pk])

    def test_orden(self):
        self.assertEqual(self.ids(orden="precio"), [self.casa.pk, self.pesebre.pk])
        self.assertEqual(self.ids(orden="-precio"), [self.pesebre.pk, self.casa.pk])
        self.assertEqual(self.ids(orden="nombre"), [self.casa.pk, self.pesebre.pk])
        self.assertEqual(self.api.get(PRODUCTOS, {"orden": "azar"}).status_code, 400)
        self.assertEqual(self.api.get(PRODUCTOS, {"activo": "quizas"}).status_code, 400)


class ResumenYSlugTests(_Base):
    def test_resumen_del_catalogo(self):
        casa = crear_producto(
            categoria=self.sub,
            nombre="Casa colonial",
            variantes=[
                {"nombre": "Nro 1", "precio": "45.00"},
                {"nombre": "Nro 2", "precio": "80.00"},
            ],
        )
        uno, dos = casa.variantes.order_by("orden", "id")
        inventario.ajustar_stock(uno.pk, 10, "Carga")
        inventario.ajustar_stock(dos.pk, 2, "Carga")
        crear_producto(categoria=self.sub, nombre="Palmera", activo=False)
        resumen = self.api.get(f"{PRODUCTOS}resumen/").json()
        self.assertEqual(
            resumen,
            {"total_productos": 2, "activos": 1, "con_stock_bajo": 1, "valorizacion": "610.00"},
        )

    def test_slug_editable_y_unico(self):
        producto = crear_producto(categoria=self.sub, nombre="Casa colonial")
        url = f"{PRODUCTOS}{producto.pk}/"
        self.assertEqual(
            self.api.patch(url, {"slug": "casa-del-pueblo"}, format="json").json()["slug"],
            "casa-del-pueblo",
        )
        otro = crear_producto(categoria=self.sub, nombre="Otra casa")
        respuesta = self.api.patch(
            f"{PRODUCTOS}{otro.pk}/", {"slug": "casa-del-pueblo"}, format="json"
        )
        self.assertIn("slug", respuesta.json()["campos"])
        self.assertEqual(
            self.api.patch(url, {"slug": "con espacios"}, format="json").status_code, 400
        )
        regenerado = self.api.patch(url, {"slug": ""}, format="json").json()["slug"]
        self.assertEqual(regenerado, "casa-colonial")


class VariantesTests(_Base):
    def setUp(self):
        super().setUp()
        self.producto = crear_producto(
            categoria=self.sub,
            nombre="Casa colonial",
            variantes=[
                {"nombre": "Nro 1", "precio": "45.00"},
                {"nombre": "Nro 2", "precio": "60.00"},
            ],
        )
        self.uno, self.dos = self.producto.variantes.order_by("orden", "id")
        self.url = f"{PRODUCTOS}{self.producto.pk}/variantes/"

    def test_crear_con_sku_automatico_y_stock_en_cero(self):
        respuesta = self.api.post(self.url, {"nombre": "Nro 3", "precio": "75.00"}, format="json")
        self.assertEqual(respuesta.status_code, 201)
        nueva = VarianteProducto.objects.get(nombre="Nro 3")
        self.assertEqual(nueva.sku, "CASA-COLONIAL-NRO-3")
        self.assertEqual(nueva.orden, 2)
        self.assertEqual(inventario.obtener_stock(nueva.pk), 0)
        self.assertTrue(self.auditados(accion="crear", objeto_tipo="variante").exists())

    def test_sku_escrito_se_normaliza_y_debe_ser_unico(self):
        self.api.post(
            self.url, {"nombre": "Nro 3", "precio": "75.00", "sku": " casa-n3 "}, format="json"
        )
        self.assertTrue(VarianteProducto.objects.filter(sku="CASA-N3").exists())
        respuesta = self.api.post(
            self.url, {"nombre": "Nro 4", "precio": "80.00", "sku": "casa-n3"}, format="json"
        )
        self.assertIn("sku", respuesta.json()["campos"])

    def test_tamano_repetido(self):
        respuesta = self.api.post(self.url, {"nombre": "Nro 1", "precio": "10.00"}, format="json")
        self.assertEqual(respuesta.status_code, 400)

    def test_editar_precio_queda_en_auditoria(self):
        self.api.patch(f"{self.url}{self.uno.pk}/", {"precio": "49.90"}, format="json")
        registro = self.auditados(accion="actualizar", objeto_tipo="variante").get()
        self.assertEqual(registro.datos_antes["precio"], "45.00")
        self.assertEqual(registro.datos_despues["precio"], "49.90")

    def test_no_se_desactiva_la_ultima_variante_activa(self):
        respuesta = self.api.patch(f"{self.url}{self.uno.pk}/", {"activa": False}, format="json")
        self.assertEqual(respuesta.status_code, 200)
        respuesta = self.api.patch(f"{self.url}{self.dos.pk}/", {"activa": False}, format="json")
        self.assertEqual(respuesta.status_code, 409)
        self.assertEqual(respuesta.json()["error"], "sin_variante_activa")
        self.dos.refresh_from_db()
        self.assertTrue(self.dos.activa)
        self.assertEqual(self.auditados(accion="desactivar").count(), 1)

    def test_variante_de_otro_producto(self):
        otra = crear_variante(crear_producto(nombre="Otro"), nombre="X")
        respuesta = self.api.patch(f"{self.url}{otra.pk}/", {"precio": "1.00"}, format="json")
        self.assertEqual(respuesta.status_code, 404)

    def test_reordenar(self):
        respuesta = self.api.post(
            f"{self.url}orden/", {"ids": [self.dos.pk, self.uno.pk]}, format="json"
        )
        self.assertEqual(
            [v["id"] for v in respuesta.json()["variantes"]], [self.dos.pk, self.uno.pk]
        )
        registro = self.auditados(accion="reordenar").get()
        self.assertEqual(registro.datos_despues, {"orden": [self.dos.pk, self.uno.pk]})
        for ids in ([self.uno.pk], [self.uno.pk, self.uno.pk], [self.uno.pk, 99999]):
            with self.subTest(ids=ids):
                respuesta = self.api.post(f"{self.url}orden/", {"ids": ids}, format="json")
                self.assertEqual(respuesta.json()["error"], "orden_invalido")


class ImagenTests(_Base):
    def setUp(self):
        super().setUp()
        self.producto = crear_producto(categoria=self.sub, nombre="Casa colonial")
        self.url = f"{PRODUCTOS}{self.producto.pk}/imagen/"

    def subir(self, archivo=None, **extra):
        datos = {"imagen": archivo or imagen_falsa(), "texto_alternativo": "Casa blanca", **extra}
        return self.api.post(self.url, datos, format="multipart")

    def test_subir_a_la_carpeta_de_productos(self):
        with mock.patch(SUBIDA, return_value=recurso()) as subida:
            respuesta = self.subir()
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(subida.call_args.kwargs["folder"], "belenes-joshua/productos")
        imagen = respuesta.json()["imagen"]
        self.assertEqual(imagen["public_id"], "belenes-joshua/productos/abc123")
        self.assertEqual(imagen["texto_alternativo"], "Casa blanca")
        self.assertNotIn("imagenes", respuesta.json())
        self.assertTrue(self.auditados(accion="crear", objeto_tipo="imagen").exists())

    def test_sin_imagen_el_detalle_devuelve_null(self):
        self.assertIsNone(self.api.get(f"{PRODUCTOS}{self.producto.pk}/").json()["imagen"])

    def test_subir_otra_reemplaza_y_libera_la_anterior(self):
        crear_imagen(self.producto, nombre="vieja.jpg")
        with (
            mock.patch(SUBIDA, return_value=recurso()),
            mock.patch(BORRADO) as borrado,
            self.captureOnCommitCallbacks(execute=True),
        ):
            respuesta = self.subir()
        self.assertEqual(respuesta.json()["imagen"]["public_id"], "belenes-joshua/productos/abc123")
        borrado.assert_called_once()
        self.assertEqual(borrado.call_args.args[0], "catalogo/productos/vieja")
        registro = self.auditados(accion="actualizar", objeto_tipo="imagen").get()
        self.assertEqual(registro.datos_antes["public_id"], "catalogo/productos/vieja")

    def test_formato_y_tamano(self):
        with mock.patch(SUBIDA) as subida:
            for archivo in (imagen_falsa("doc.pdf"), imagen_falsa(tamano=5 * 1024 * 1024 + 1)):
                with self.subTest(archivo=archivo.name):
                    respuesta = self.subir(archivo)
                    self.assertEqual(respuesta.status_code, 400)
                    self.assertEqual(respuesta.json()["error"], "imagen_invalida")
        subida.assert_not_called()

    def test_texto_alternativo_obligatorio(self):
        with mock.patch(SUBIDA) as subida:
            self.assertEqual(self.subir(texto_alternativo="").status_code, 400)
        subida.assert_not_called()

    def test_falla_de_cloudinary(self):
        import cloudinary.exceptions

        with mock.patch(SUBIDA, side_effect=cloudinary.exceptions.Error("caído")):
            respuesta = self.subir()
        self.assertEqual(respuesta.status_code, 502)
        self.producto.refresh_from_db()
        self.assertFalse(self.producto.imagen)

    def test_editar_texto_alternativo(self):
        crear_imagen(self.producto)
        respuesta = self.api.patch(self.url, {"texto_alternativo": "Vista lateral"}, format="json")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["imagen"]["texto_alternativo"], "Vista lateral")
        self.assertEqual([r.accion for r in self.auditados(objeto_tipo="imagen")], ["actualizar"])
        vacio = self.api.patch(self.url, {"texto_alternativo": "  "}, format="json")
        self.assertEqual(vacio.status_code, 400)

    def test_editar_o_eliminar_sin_imagen_da_404(self):
        self.assertEqual(
            self.api.patch(self.url, {"texto_alternativo": "x"}, format="json").status_code, 404
        )
        self.assertEqual(self.api.delete(self.url).status_code, 404)

    def test_eliminar_borra_de_cloudinary_si_nadie_mas_la_usa(self):
        crear_imagen(self.producto, nombre="unica.jpg")
        with mock.patch(BORRADO) as borrado, self.captureOnCommitCallbacks(execute=True):
            cuerpo = self.api.delete(self.url).json()
        borrado.assert_called_once()
        self.assertEqual(borrado.call_args.args[0], "catalogo/productos/unica")
        self.assertIsNone(cuerpo["imagen"])
        registro = self.auditados(accion="eliminar").get()
        self.assertEqual(registro.datos_antes["public_id"], "catalogo/productos/unica")

    def test_no_borra_un_archivo_compartido_ni_una_imagen_base(self):
        crear_imagen(self.producto, nombre="compartida.jpg")
        crear_imagen(crear_producto(nombre="Otro"), nombre="compartida.jpg")
        con_base = crear_producto(categoria=self.sub, nombre="Con base")
        con_base.imagen = "belenes-joshua/base/casa.jpg"
        con_base.texto_alternativo = "Casa"
        con_base.save()
        with mock.patch(BORRADO) as borrado, self.captureOnCommitCallbacks(execute=True):
            self.api.delete(self.url)
            self.api.delete(f"{PRODUCTOS}{con_base.pk}/imagen/")
        borrado.assert_not_called()
        self.assertEqual(self.auditados(accion="eliminar").count(), 2)


@override_settings(
    FRONTEND_REVALIDACION_URL="http://frontend/api/revalidar", REVALIDACION_SECRETO="s3cr3to"
)
class RevalidacionTests(_Base):
    def test_cada_cambio_avisa_al_frontend_tras_el_commit(self):
        with (
            mock.patch("apps.core.revalidacion.threading.Thread") as hilo,
            self.captureOnCommitCallbacks(execute=True),
        ):
            self.api.post(f"{BASE}categorias/", {"nombre": "Viñedos"}, format="json")
        hilo.assert_called_once()
        url, secreto, etiquetas = hilo.call_args.kwargs["args"]
        self.assertEqual(
            (url, secreto, etiquetas), ("http://frontend/api/revalidar", "s3cr3to", ["catalogo"])
        )

    def test_un_error_de_validacion_no_avisa(self):
        with (
            mock.patch("apps.core.revalidacion.threading.Thread") as hilo,
            self.captureOnCommitCallbacks(execute=True),
        ):
            self.api.post(f"{BASE}categorias/", {"nombre": ""}, format="json")
        hilo.assert_not_called()


class PrecioDecimalTests(_Base):
    def test_el_detalle_devuelve_montos_como_texto(self):
        producto = crear_producto(categoria=self.sub, precio="19.90")
        variante = self.api.get(f"{PRODUCTOS}{producto.pk}/").json()["variantes"][0]
        self.assertEqual(variante["precio"], "19.90")
        self.assertEqual(Decimal(variante["precio"]), Decimal("19.90"))
