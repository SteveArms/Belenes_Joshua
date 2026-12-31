from unittest import mock

from cloudinary import CloudinaryResource
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from apps.auditoria.models import RegistroAuditoria
from apps.contenido.models import PaginaNosotros, PasoProceso, ValorMarca
from apps.core.campos import TAMANO_MAXIMO_IMAGEN
from apps.usuarios.services import asignar_rol

LISTA_VALORES = reverse("admin:contenido_valormarca_changelist")
PAGINA = reverse("admin:contenido_paginanosotros_changelist")


class AdminContenidoTests(TestCase):
    def entrar(self, rol):
        usuario = get_user_model().objects.create_user(
            email=f"{rol}@ejemplo.com", password="Clave-segura-1"
        )
        asignar_rol(usuario.email, rol)
        usuario.refresh_from_db()
        self.client.force_login(usuario)
        return usuario

    def test_la_pagina_es_un_registro_unico(self):
        self.entrar("administrador")
        respuesta = self.client.get(PAGINA, follow=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(PaginaNosotros.objects.count(), 1)
        agregar = self.client.get(reverse("admin:contenido_paginanosotros_add"))
        borrar = self.client.get(reverse("admin:contenido_paginanosotros_delete", args=(1,)))
        self.assertEqual((agregar.status_code, borrar.status_code), (403, 403))

    def test_catalogo_edita_pero_no_borra(self):
        usuario = self.entrar("catalogo")
        valor = ValorMarca.objects.create(titulo="A", descripcion="x", orden=1)
        self.assertEqual(self.client.get(PAGINA, follow=True).status_code, 200)
        respuesta = self.client.post(
            LISTA_VALORES,
            {
                "form-TOTAL_FORMS": 1,
                "form-INITIAL_FORMS": 1,
                "form-0-id": valor.pk,
                "form-0-orden": 5,
                "form-0-activo": "on",
                "_save": "Guardar",
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        valor.refresh_from_db()
        self.assertEqual(valor.orden, 5)
        registro = RegistroAuditoria.objects.get(modulo="contenido")
        self.assertEqual((registro.accion, registro.usuario_id), ("reordenar", usuario.pk))
        borrar = self.client.get(reverse("admin:contenido_valormarca_delete", args=(valor.pk,)))
        self.assertEqual(borrar.status_code, 403)

    def test_otros_roles_no_entran(self):
        for rol in ("inventario", "pedidos"):
            with self.subTest(rol):
                self.entrar(rol)
                self.assertEqual(self.client.get(LISTA_VALORES).status_code, 403)
                self.assertEqual(self.client.get(PAGINA).status_code, 403)
        self.assertFalse(PaginaNosotros.objects.exists())

    def test_borrar_en_lote_queda_auditado(self):
        self.entrar("administrador")
        ids = [ValorMarca.objects.create(titulo=t, descripcion="x").pk for t in "AB"]
        self.client.post(
            LISTA_VALORES,
            {"action": "delete_selected", "_selected_action": ids, "post": "yes"},
        )
        self.assertFalse(ValorMarca.objects.exists())
        eliminados = RegistroAuditoria.objects.filter(modulo="contenido", accion="eliminar")
        self.assertEqual(eliminados.count(), 2)

    def subir_paso(self, nombre, contenido):
        recurso = CloudinaryResource(
            public_id="belenes-joshua/nosotros/nueva",
            version=7,
            format="png",
            type="upload",
            resource_type="image",
        )
        with mock.patch("cloudinary.uploader.upload_resource", return_value=recurso) as subir:
            respuesta = self.client.post(
                reverse("admin:contenido_pasoproceso_add"),
                {
                    "titulo": "Tallado",
                    "descripcion": "x",
                    "orden": 1,
                    "activo": "on",
                    "texto_alternativo": "Tallado",
                    "imagen": SimpleUploadedFile(nombre, contenido),
                },
            )
        return respuesta, subir

    def test_sube_la_imagen_y_muestra_la_miniatura(self):
        self.entrar("administrador")
        respuesta, subir = self.subir_paso("foto.png", b"x")
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(subir.call_args.kwargs["folder"], "belenes-joshua/nosotros")
        lista = self.client.get(reverse("admin:contenido_pasoproceso_changelist"))
        self.assertContains(lista, "belenes-joshua/nosotros/nueva")

    def test_rechaza_imagenes_no_permitidas(self):
        self.entrar("administrador")
        for nombre, contenido, mensaje in (
            ("foto.gif", b"x", "Formato no permitido"),
            ("foto.png", b"0" * (TAMANO_MAXIMO_IMAGEN + 1), "más de 5 MB"),
        ):
            with self.subTest(nombre):
                respuesta, subir = self.subir_paso(nombre, contenido)
                self.assertContains(respuesta, mensaje)
                subir.assert_not_called()
        self.assertFalse(PasoProceso.objects.exists())
