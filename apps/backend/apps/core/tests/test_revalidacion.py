import json
import urllib.error
from unittest import mock

from django.test import TestCase, override_settings

from apps.core import revalidacion

URL = "http://frontend/api/revalidar"
URLOPEN = "apps.core.revalidacion.urllib.request.urlopen"
SLEEP = "apps.core.revalidacion.time.sleep"


def error_http(codigo):
    return urllib.error.HTTPError(URL, codigo, "error", {}, None)


def enviar():
    return revalidacion._enviar(URL, "s3cr3to", ["catalogo"])


class RevalidacionTests(TestCase):
    @override_settings(FRONTEND_REVALIDACION_URL="", REVALIDACION_SECRETO="")
    def test_sin_configuracion_no_hace_nada(self):
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            revalidacion.revalidar_frontend("catalogo")
        self.assertEqual(callbacks, [])

    def test_envia_el_secreto_y_las_etiquetas(self):
        with mock.patch(URLOPEN) as urlopen, mock.patch(SLEEP) as espera:
            self.assertTrue(enviar())
        peticion = urlopen.call_args.args[0]
        self.assertEqual(peticion.get_header("Authorization"), "Bearer s3cr3to")
        self.assertEqual(json.loads(peticion.data), {"tags": ["catalogo"]})
        espera.assert_not_called()

    def test_reintenta_tras_un_corte_y_luego_lo_logra(self):
        fallos = [OSError("conexión rechazada"), error_http(503), mock.MagicMock()]
        with mock.patch(URLOPEN, side_effect=fallos) as urlopen, mock.patch(SLEEP) as espera:
            self.assertTrue(enviar())
        self.assertEqual(urlopen.call_count, 3)
        self.assertEqual([c.args[0] for c in espera.call_args_list], [1, 3])

    def test_se_rinde_tras_tres_intentos_sin_lanzar_error(self):
        with (
            mock.patch(URLOPEN, side_effect=OSError("caído")) as urlopen,
            mock.patch(SLEEP),
            self.assertLogs("apps.core.revalidacion", level="WARNING") as logs,
        ):
            self.assertFalse(enviar())
        self.assertEqual(urlopen.call_count, 3)
        self.assertIn("tras 3 intentos", logs.output[0])

    def test_un_secreto_incorrecto_no_se_reintenta(self):
        with (
            mock.patch(URLOPEN, side_effect=error_http(401)) as urlopen,
            mock.patch(SLEEP) as espera,
            self.assertLogs("apps.core.revalidacion", level="ERROR"),
        ):
            self.assertFalse(enviar())
        self.assertEqual(urlopen.call_count, 1)
        espera.assert_not_called()
