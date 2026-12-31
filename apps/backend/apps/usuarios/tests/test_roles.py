from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management import CommandError, call_command
from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalogo.tests.fabricas import crear_producto
from apps.inventario.models import MovimientoInventario, Stock, TipoMovimiento
from apps.usuarios import roles, services
from apps.usuarios.exceptions import RolInvalido, UsuarioNoEncontrado

Usuario = get_user_model()
CLAVE = "Clave-segura-1"


def permisos(rol):
    grupo = Group.objects.get(name=rol)
    return {
        f"{p.content_type.app_label}.{p.codename}"
        for p in grupo.permissions.select_related("content_type")
    }


class GruposTests(TestCase):
    def test_las_migraciones_crean_los_roles(self):
        self.assertEqual(
            set(Group.objects.values_list("name", flat=True)),
            {
                roles.ADMINISTRADOR,
                roles.ENCARGADO_INVENTARIO,
                roles.ENCARGADO_CATALOGO,
                roles.ENCARGADO_PEDIDOS,
            },
        )

    def test_permisos_de_cada_rol(self):
        self.assertEqual(
            permisos(roles.ENCARGADO_INVENTARIO),
            {
                "catalogo.view_categoria",
                "catalogo.view_producto",
                "catalogo.view_varianteproducto",
                "inventario.view_stock",
                "inventario.add_stock",
                "inventario.change_stock",
                "inventario.view_movimientoinventario",
                "inventario.view_reservastock",
            },
        )
        catalogo = permisos(roles.ENCARGADO_CATALOGO)
        self.assertIn("catalogo.add_producto", catalogo)
        self.assertIn("catalogo.change_varianteproducto", catalogo)
        self.assertIn("inventario.view_stock", catalogo)
        self.assertNotIn("inventario.change_stock", catalogo)
        self.assertFalse(any(p.startswith("catalogo.delete_") for p in catalogo))

        administrador = permisos(roles.ADMINISTRADOR)
        for permiso in (
            "catalogo.delete_producto",
            "inventario.change_stock",
            "usuarios.change_usuario",
            "usuarios.view_direccion",
        ):
            self.assertIn(permiso, administrador)

    def test_movimientos_y_reservas_son_de_lectura_para_todos(self):
        for rol in roles.PERMISOS:
            for modelo in ("movimientoinventario", "reservastock"):
                for accion in ("add", "change", "delete"):
                    with self.subTest(rol=rol, permiso=f"{accion}_{modelo}"):
                        self.assertNotIn(f"inventario.{accion}_{modelo}", permisos(rol))
        self.assertIn("inventario.view_movimientoinventario", permisos(roles.ADMINISTRADOR))

    def test_carritos_solo_los_consulta_el_administrador(self):
        for modelo in ("carrito", "itemcarrito"):
            self.assertIn(f"carrito.view_{modelo}", permisos(roles.ADMINISTRADOR))
            for rol in roles.PERMISOS:
                for accion in ("add", "change", "delete"):
                    with self.subTest(rol=rol, permiso=f"{accion}_{modelo}"):
                        self.assertNotIn(f"carrito.{accion}_{modelo}", permisos(rol))
        for rol in (roles.ENCARGADO_INVENTARIO, roles.ENCARGADO_CATALOGO, roles.ENCARGADO_PEDIDOS):
            self.assertFalse(any(p.startswith("carrito.") for p in permisos(rol)))

    def test_permisos_del_encargado_de_pedidos(self):
        self.assertEqual(
            permisos(roles.ENCARGADO_PEDIDOS),
            {
                "facturacion.view_pedido",
                "facturacion.change_pedido",
                "facturacion.view_lineapedido",
                "facturacion.view_historialestadopedido",
                "facturacion.view_configuraciontienda",
                "contacto.view_mensajecontacto",
                "contacto.change_mensajecontacto",
            },
        )

    def test_el_administrador_gestiona_los_mensajes_de_contacto(self):
        administrador = permisos(roles.ADMINISTRADOR)
        for accion in ("view", "change", "delete"):
            self.assertIn(f"contacto.{accion}_mensajecontacto", administrador)

    def test_administrador_y_catalogo_editan_el_contenido_de_la_web(self):
        for rol in (roles.ADMINISTRADOR, roles.ENCARGADO_CATALOGO):
            for permiso in ("change_paginanosotros", "add_valormarca", "change_miembroequipo"):
                with self.subTest(rol=rol, permiso=permiso):
                    self.assertIn(f"contenido.{permiso}", permisos(rol))
        catalogo = permisos(roles.ENCARGADO_CATALOGO)
        self.assertFalse(any(p.startswith("contenido.delete_") for p in catalogo))
        for rol in (roles.ENCARGADO_INVENTARIO, roles.ENCARGADO_PEDIDOS):
            self.assertFalse(any(p.startswith("contenido.") for p in permisos(rol)))

    def test_el_administrador_gestiona_pedidos_y_configuracion(self):
        administrador = permisos(roles.ADMINISTRADOR)
        for permiso in (
            "facturacion.view_pedido",
            "facturacion.change_pedido",
            "facturacion.delete_pedido",
            "facturacion.view_configuraciontienda",
            "facturacion.change_configuraciontienda",
            "facturacion.view_historialestadopedido",
        ):
            self.assertIn(permiso, administrador)

    def test_lineas_e_historial_de_pedidos_son_de_lectura_para_todos(self):
        for rol in roles.PERMISOS:
            for modelo in ("lineapedido", "historialestadopedido", "correlativopedido"):
                for accion in ("add", "change", "delete"):
                    with self.subTest(rol=rol, permiso=f"{accion}_{modelo}"):
                        self.assertNotIn(f"facturacion.{accion}_{modelo}", permisos(rol))

    def test_auditoria_solo_la_consulta_el_administrador(self):
        self.assertIn("auditoria.view_registroauditoria", permisos(roles.ADMINISTRADOR))
        for rol in roles.PERMISOS:
            for accion in ("add", "change", "delete"):
                with self.subTest(rol=rol, accion=accion):
                    self.assertNotIn(f"auditoria.{accion}_registroauditoria", permisos(rol))
        for rol in (roles.ENCARGADO_INVENTARIO, roles.ENCARGADO_CATALOGO, roles.ENCARGADO_PEDIDOS):
            self.assertFalse(any(p.startswith("auditoria.") for p in permisos(rol)))

    def test_sincronizar_varias_veces_no_duplica(self):
        antes = {rol: permisos(rol) for rol in roles.PERMISOS}
        roles.sincronizar_roles(Group, Permission)
        roles.sincronizar_roles(Group, Permission)
        self.assertEqual(Group.objects.count(), len(roles.PERMISOS))
        self.assertEqual({rol: permisos(rol) for rol in roles.PERMISOS}, antes)

    def test_sincronizar_restaura_permisos_quitados(self):
        Group.objects.get(name=roles.ENCARGADO_CATALOGO).permissions.clear()
        roles.sincronizar_roles(Group, Permission)
        self.assertIn("catalogo.add_producto", permisos(roles.ENCARGADO_CATALOGO))


class AsignarRolTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password=CLAVE)

    def test_asigna_el_rol_y_marca_como_staff(self):
        for texto, esperado in (
            ("inventario", roles.ENCARGADO_INVENTARIO),
            ("Encargado de catálogo", roles.ENCARGADO_CATALOGO),
            ("ADMINISTRADOR", roles.ADMINISTRADOR),
        ):
            with self.subTest(texto=texto):
                self.assertEqual(services.asignar_rol(" Ana@Ejemplo.com ", texto), esperado)
                self.usuario.refresh_from_db()
                self.assertTrue(self.usuario.is_staff)
                self.assertEqual(
                    list(self.usuario.groups.values_list("name", flat=True)), [esperado]
                )

    def test_conserva_grupos_que_no_son_roles(self):
        otro = Group.objects.create(name="Boletín")
        self.usuario.groups.add(otro)
        services.asignar_rol(self.usuario.email, "catalogo")
        self.assertIn(otro, self.usuario.groups.all())

    def test_errores(self):
        with self.assertRaisesMessage(RolInvalido, "inventario (Encargado de inventario)"):
            services.asignar_rol(self.usuario.email, "cajero")
        with self.assertRaises(UsuarioNoEncontrado):
            services.asignar_rol("nadie@ejemplo.com", "inventario")
        self.usuario.refresh_from_db()
        self.assertFalse(self.usuario.is_staff)

    def test_comando(self):
        salida = StringIO()
        call_command("asignar_rol", "ana@ejemplo.com", "Encargado de inventario", stdout=salida)
        self.assertIn("ahora tiene el rol Encargado de inventario", salida.getvalue())
        with self.assertRaisesMessage(CommandError, "no existe"):
            call_command("asignar_rol", "ana@ejemplo.com", "cajero")
        with self.assertRaisesMessage(CommandError, "No existe un usuario"):
            call_command("asignar_rol", "otro@ejemplo.com", "inventario")


class AccesoPorRolTests(TestCase):
    def setUp(self):
        self.producto = crear_producto(nombre="Casa colonial")
        variante = self.producto.variantes.get()
        self.stock = Stock.objects.create(variante_id=variante.pk, cantidad_disponible=5)
        self.movimiento = MovimientoInventario.objects.create(
            variante_id=variante.pk, tipo=TipoMovimiento.ENTRADA, cantidad=5, stock_resultante=5
        )

    def con_rol(self, rol):
        usuario = Usuario.objects.create_user(email=f"{rol}@ejemplo.com", password=CLAVE)
        services.asignar_rol(usuario.email, rol)
        self.client.force_login(usuario)
        api = APIClient()
        api.force_authenticate(usuario)
        return usuario, api

    def acciones_de_stock(self):
        formulario = self.client.get("/admin/inventario/stock/").context["action_form"]
        return [valor for valor, _ in formulario.fields["action"].choices] if formulario else []

    def estados_admin(self, rutas):
        return {ruta: self.client.get(ruta).status_code for ruta in rutas}

    def estados_api(self, api):
        variante_id = self.stock.variante_id
        entrada = {"variante_id": variante_id, "cantidad": 1, "motivo": "Compra"}
        return {
            "stock": api.get("/api/inventario/stock/").status_code,
            "movimientos": api.get("/api/inventario/movimientos/").status_code,
            "entradas": api.post("/api/inventario/entradas/", entrada, format="json").status_code,
            "ajustes": api.post(
                "/api/inventario/ajustes/",
                {"variante_id": variante_id, "nueva_cantidad": 3, "motivo": "Conteo"},
                format="json",
            ).status_code,
        }

    def test_encargado_de_inventario(self):
        _, api = self.con_rol("inventario")
        producto = f"/admin/catalogo/producto/{self.producto.pk}/change/"

        self.assertEqual(
            self.estados_admin(
                [
                    "/admin/catalogo/producto/",
                    producto,
                    "/admin/catalogo/producto/add/",
                    "/admin/inventario/stock/",
                    f"/admin/inventario/stock/{self.stock.pk}/movimiento/",
                    "/admin/inventario/movimientoinventario/",
                    "/admin/inventario/reservastock/",
                    "/admin/usuarios/usuario/",
                ]
            ),
            {
                "/admin/catalogo/producto/": 200,
                producto: 200,
                "/admin/catalogo/producto/add/": 403,
                "/admin/inventario/stock/": 200,
                f"/admin/inventario/stock/{self.stock.pk}/movimiento/": 200,
                "/admin/inventario/movimientoinventario/": 200,
                "/admin/inventario/reservastock/": 200,
                "/admin/usuarios/usuario/": 403,
            },
        )
        self.assertEqual(self.client.post(producto, {"nombre": "Otro"}).status_code, 403)
        self.assertIn("registrar_movimiento", self.acciones_de_stock())
        self.assertEqual(
            self.estados_api(api),
            {"stock": 200, "movimientos": 200, "entradas": 201, "ajustes": 200},
        )

    def test_encargado_de_catalogo(self):
        _, api = self.con_rol("catalogo")

        self.assertEqual(
            self.estados_admin(
                [
                    "/admin/catalogo/producto/add/",
                    "/admin/catalogo/categoria/add/",
                    "/admin/inventario/stock/",
                    "/admin/inventario/stock/add/",
                    f"/admin/inventario/stock/{self.stock.pk}/movimiento/",
                    "/admin/inventario/movimientoinventario/",
                    "/admin/usuarios/usuario/",
                ]
            ),
            {
                "/admin/catalogo/producto/add/": 200,
                "/admin/catalogo/categoria/add/": 200,
                "/admin/inventario/stock/": 200,
                "/admin/inventario/stock/add/": 403,
                f"/admin/inventario/stock/{self.stock.pk}/movimiento/": 403,
                "/admin/inventario/movimientoinventario/": 403,
                "/admin/usuarios/usuario/": 403,
            },
        )
        self.assertNotIn("registrar_movimiento", self.acciones_de_stock())
        self.assertEqual(
            self.estados_api(api),
            {"stock": 403, "movimientos": 403, "entradas": 403, "ajustes": 403},
        )
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.cantidad_disponible, 5)

    def test_administrador(self):
        usuario, api = self.con_rol("administrador")

        rutas = [
            "/admin/catalogo/producto/add/",
            "/admin/inventario/stock/add/",
            "/admin/inventario/movimientoinventario/",
            "/admin/usuarios/usuario/",
            f"/admin/usuarios/usuario/{usuario.pk}/change/",
        ]
        self.assertEqual(self.estados_admin(rutas), dict.fromkeys(rutas, 200))
        formulario = self.client.get(f"/admin/usuarios/usuario/{usuario.pk}/change/")
        campos = formulario.context["adminform"].form.fields
        self.assertNotIn("is_superuser", campos)
        self.assertNotIn("user_permissions", campos)
        self.assertIn("groups", campos)
        self.assertEqual(
            self.estados_api(api),
            {"stock": 200, "movimientos": 200, "entradas": 201, "ajustes": 200},
        )

    def test_usuario_normal_sin_rol(self):
        usuario = Usuario.objects.create_user(email="cliente@ejemplo.com", password=CLAVE)
        api = APIClient()
        api.force_authenticate(usuario)
        self.assertEqual(
            self.estados_api(api),
            {"stock": 403, "movimientos": 403, "entradas": 403, "ajustes": 403},
        )

    def test_movimientos_y_reservas_de_solo_lectura_incluso_para_superusuario(self):
        for usuario in (
            Usuario.objects.create_superuser(email="root@ejemplo.com", password=CLAVE),
            self.con_rol("administrador")[0],
        ):
            self.client.force_login(usuario)
            base = "/admin/inventario/movimientoinventario/"
            with self.subTest(usuario=usuario.email):
                self.assertEqual(self.client.get(f"{base}add/").status_code, 403)
                self.assertEqual(
                    self.client.post(f"{base}{self.movimiento.pk}/delete/").status_code, 403
                )
                self.assertEqual(
                    self.client.post(
                        f"{base}{self.movimiento.pk}/change/", {"cantidad": 99}
                    ).status_code,
                    403,
                )
                self.assertEqual(
                    self.client.get("/admin/inventario/reservastock/add/").status_code, 403
                )
        self.movimiento.refresh_from_db()
        self.assertEqual(self.movimiento.cantidad, 5)
