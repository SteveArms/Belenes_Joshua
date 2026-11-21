import json
from unittest import mock

from django.test import TestCase, override_settings

from apps.core import revalidacion


class RevalidacionTests(TestCase):
    @override_settings(FRONTEND_REVALIDACION_URL="", REVALIDACION_SECRETO="")
    def test_sin_configuracion_no_hace_nada(self):
        with self.captureOnCommitCallbacks(execute=True) as callbacks:
            revalidacion.revalidar_frontend("catalogo")
        self.assertEqual(callbacks, [])

    def test_envia_el_secreto_y_las_etiquetas(self):
        with mock.patch("apps.core.revalidacion.urllib.request.urlopen") as urlopen:
            revalidacion._enviar("http://frontend/api/revalidar", "s3cr3to", ["catalogo"])
        peticion = urlopen.call_args.args[0]
        self.assertEqual(peticion.get_header("Authorization"), "Bearer s3cr3to")
        self.assertEqual(json.loads(peticion.data), {"tags": ["catalogo"]})

    def test_un_frontend_caido_no_lanza_error(self):
        with (
            mock.patch(
                "apps.core.revalidacion.urllib.request.urlopen", side_effect=OSError("caído")
            ),
            self.assertLogs("apps.core.revalidacion", level="WARNING"),
        ):
            revalidacion._enviar("http://frontend/api/revalidar", "s3cr3to", ["catalogo"])
