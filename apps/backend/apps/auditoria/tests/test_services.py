from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIRequestFactory

from apps.auditoria import services
from apps.auditoria.models import RegistroAuditoria


class RegistrarTests(TestCase):
    def test_guarda_todos_los_datos(self):
        registro = services.registrar(
            services.Accion.ACTUALIZAR,
            "catalogo",
            usuario_id=7,
            objeto_tipo="variante",
            objeto_id=15,
            descripcion="Cambio de precio",
            datos_antes={"precio": Decimal("10.50")},
            datos_despues={"precio": Decimal("12.00")},
            ip="192.0.2.1",
        )
        registro.refresh_from_db()
        self.assertEqual(registro.usuario_id, 7)
        self.assertEqual(registro.objeto_id, "15")
        self.assertEqual(registro.datos_antes, {"precio": "10.50"})
        self.assertEqual(registro.datos_despues, {"precio": "12.00"})
        self.assertEqual(registro.ip, "192.0.2.1")
        self.assertIsNotNone(registro.fecha)

    def test_campos_opcionales(self):
        registro = services.registrar("vencer_pedidos", "facturacion")
        self.assertIsNone(registro.usuario_id)
        self.assertEqual(registro.objeto_id, "")
        self.assertIsNone(registro.datos_antes)

    def test_ip_de_usa_remote_addr(self):
        request = APIRequestFactory().get("/", REMOTE_ADDR="198.51.100.4")
        self.assertEqual(services.ip_de(request), "198.51.100.4")


class AdminAuditoriaTests(TestCase):
    def setUp(self):
        superusuario = get_user_model().objects.create_superuser(
            email="root@ejemplo.com", password="Clave-segura-1"
        )
        self.client.force_login(superusuario)
        self.registro = services.registrar("crear", "catalogo", usuario_id=1)

    def test_se_puede_consultar(self):
        lista = reverse("admin:auditoria_registroauditoria_changelist")
        detalle = reverse("admin:auditoria_registroauditoria_change", args=[self.registro.pk])
        self.assertEqual(self.client.get(lista).status_code, 200)
        self.assertEqual(self.client.get(detalle).status_code, 200)

    def test_es_de_solo_lectura_incluso_para_el_superusuario(self):
        agregar = reverse("admin:auditoria_registroauditoria_add")
        borrar = reverse("admin:auditoria_registroauditoria_delete", args=[self.registro.pk])
        self.assertEqual(self.client.get(agregar).status_code, 403)
        self.assertEqual(self.client.post(borrar, {"post": "yes"}).status_code, 403)
        detalle = reverse("admin:auditoria_registroauditoria_change", args=[self.registro.pk])
        self.client.post(detalle, {"descripcion": "alterado"})
        self.registro.refresh_from_db()
        self.assertEqual(self.registro.descripcion, "")
        self.assertEqual(RegistroAuditoria.objects.count(), 1)
