from django.test import TestCase
from django.urls import reverse

from apps.usuarios.models import Usuario


class ConfiguracionTiendaAdminTests(TestCase):
    def setUp(self):
        admin = Usuario.objects.create_superuser(email="admin@belenes.pe", password="clave-segura")
        self.client.force_login(admin)

    def test_el_listado_lleva_al_unico_registro(self):
        respuesta = self.client.get(reverse("admin:facturacion_configuraciontienda_changelist"))
        self.assertRedirects(
            respuesta, reverse("admin:facturacion_configuraciontienda_change", args=[1])
        )

    def test_no_se_puede_agregar_otra(self):
        respuesta = self.client.get(reverse("admin:facturacion_configuraciontienda_add"))
        self.assertEqual(respuesta.status_code, 403)
