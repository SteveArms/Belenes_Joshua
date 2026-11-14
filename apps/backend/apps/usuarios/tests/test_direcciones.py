from dataclasses import FrozenInstanceError

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.usuarios import services
from apps.usuarios.models import Direccion
from apps.usuarios.tests.test_models import crear_direccion

Usuario = get_user_model()

DIRECCIONES = "/api/usuarios/direcciones/"
DATOS = {
    "nombre_destinatario": "Ana Pérez",
    "direccion": "Av. Siempre Viva 123",
    "ciudad": "Lima",
    "departamento": "Lima",
    "telefono": "999888777",
}


def detalle(direccion_id):
    return f"{DIRECCIONES}{direccion_id}/"


class DireccionesEndpointTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(email="ana@ejemplo.com", password="x")
        self.otro = Usuario.objects.create_user(email="luis@ejemplo.com", password="x")
        self.client = APIClient()
        self.client.force_authenticate(self.usuario)

    def principales(self, usuario=None):
        return list(
            Direccion.objects.filter(
                usuario=usuario or self.usuario, es_principal=True
            ).values_list("pk", flat=True)
        )

    def test_crear_direccion_para_el_usuario_autenticado(self):
        respuesta = self.client.post(DIRECCIONES, {**DATOS, "usuario": self.otro.pk}, format="json")
        self.assertEqual(respuesta.status_code, 201)
        direccion = Direccion.objects.get(pk=respuesta.json()["id"])
        self.assertEqual(direccion.usuario, self.usuario)
        self.assertFalse(direccion.es_principal)
        self.assertEqual(direccion.referencia, "")

    def test_listar_solo_las_propias_sin_paginar(self):
        propia = crear_direccion(self.usuario)
        crear_direccion(self.otro)
        respuesta = self.client.get(DIRECCIONES)
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([d["id"] for d in respuesta.json()], [propia.pk])

    def test_no_puede_ver_editar_ni_borrar_direcciones_ajenas(self):
        ajena = crear_direccion(self.otro)
        url = detalle(ajena.pk)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(
            self.client.patch(url, {"ciudad": "Cusco"}, format="json").status_code, 404
        )
        self.assertEqual(self.client.put(url, DATOS, format="json").status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.assertEqual(self.client.get(url).json()["error"], "no_encontrado")
        ajena.refresh_from_db()
        self.assertEqual(ajena.ciudad, "Lima")

    def test_editar_y_borrar_propia(self):
        direccion = crear_direccion(self.usuario)
        respuesta = self.client.patch(detalle(direccion.pk), {"ciudad": "Cusco"}, format="json")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["ciudad"], "Cusco")

        self.assertEqual(self.client.delete(detalle(direccion.pk)).status_code, 204)
        self.assertFalse(Direccion.objects.filter(pk=direccion.pk).exists())

    def test_crear_principal_desmarca_la_anterior(self):
        anterior = crear_direccion(self.usuario, es_principal=True)
        de_otro = crear_direccion(self.otro, es_principal=True)

        respuesta = self.client.post(DIRECCIONES, {**DATOS, "es_principal": True}, format="json")

        self.assertEqual(respuesta.status_code, 201)
        self.assertEqual(self.principales(), [respuesta.json()["id"]])
        anterior.refresh_from_db()
        self.assertFalse(anterior.es_principal)
        self.assertEqual(self.principales(self.otro), [de_otro.pk])

    def test_marcar_principal_al_editar_desmarca_las_demas(self):
        anterior = crear_direccion(self.usuario, es_principal=True)
        nueva = crear_direccion(self.usuario)

        respuesta = self.client.patch(detalle(nueva.pk), {"es_principal": True}, format="json")

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self.principales(), [nueva.pk])
        anterior.refresh_from_db()
        self.assertFalse(anterior.es_principal)

    def test_volver_a_marcar_la_misma_principal(self):
        direccion = crear_direccion(self.usuario, es_principal=True)
        respuesta = self.client.patch(detalle(direccion.pk), {"es_principal": True}, format="json")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(self.principales(), [direccion.pk])

    def test_valida_campos_obligatorios_y_telefono(self):
        respuesta = self.client.post(DIRECCIONES, {"telefono": "abc"}, format="json")
        self.assertEqual(respuesta.status_code, 400)
        campos = respuesta.json()["campos"]
        for campo in ("nombre_destinatario", "direccion", "ciudad", "departamento", "telefono"):
            self.assertIn(campo, campos)

    def test_sin_sesion_devuelve_401(self):
        self.assertEqual(APIClient().get(DIRECCIONES).status_code, 401)


class InterfazPublicaTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email="ana@ejemplo.com", password="x", first_name="Ana", telefono="999"
        )

    def test_obtener_usuario_por_id(self):
        datos = services.obtener_usuario_por_id(self.usuario.pk)
        self.assertEqual(datos.id, self.usuario.pk)
        self.assertEqual(datos.email, "ana@ejemplo.com")
        self.assertEqual(datos.first_name, "Ana")
        self.assertTrue(datos.is_active)
        self.assertFalse(hasattr(datos, "password"))
        with self.assertRaises(FrozenInstanceError):
            datos.email = "otro@ejemplo.com"

    def test_obtener_usuario_inexistente_devuelve_none(self):
        self.assertIsNone(services.obtener_usuario_por_id(999999))

    def test_obtener_direccion(self):
        direccion = crear_direccion(self.usuario, es_principal=True, referencia="Frente al parque")
        datos = services.obtener_direccion(self.usuario.pk, direccion.pk)
        self.assertEqual(datos.id, direccion.pk)
        self.assertEqual(datos.usuario_id, self.usuario.pk)
        self.assertEqual(datos.referencia, "Frente al parque")
        self.assertTrue(datos.es_principal)

    def test_obtener_direccion_de_otro_usuario_devuelve_none(self):
        otro = Usuario.objects.create_user(email="luis@ejemplo.com", password="x")
        ajena = crear_direccion(otro)
        self.assertIsNone(services.obtener_direccion(self.usuario.pk, ajena.pk))
        self.assertIsNone(services.obtener_direccion(self.usuario.pk, 999999))
