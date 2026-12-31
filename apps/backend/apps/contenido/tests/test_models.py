from unittest import mock

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings

from apps.contenido.models import MiembroEquipo, PaginaNosotros, PasoProceso, ValorMarca


class PaginaUnicaTests(TestCase):
    def test_solo_puede_existir_una(self):
        PaginaNosotros(titulo="Primera").save()
        PaginaNosotros(titulo="Segunda").save()
        self.assertEqual(PaginaNosotros.objects.get().titulo, "Segunda")

    def test_no_se_puede_eliminar(self):
        pagina = PaginaNosotros.objects.create(titulo="Nosotros")
        with self.assertRaises(ValidationError):
            pagina.delete()


class ValidacionTests(TestCase):
    def test_una_imagen_exige_texto_alternativo(self):
        paso = PasoProceso(titulo="Tallado", descripcion="x", imagen="nosotros/foto")
        with self.assertRaises(ValidationError) as error:
            paso.full_clean()
        self.assertIn("texto_alternativo", error.exception.message_dict)
        pagina = PaginaNosotros(titulo="Nosotros", imagen_portada="nosotros/foto")
        with self.assertRaises(ValidationError) as error:
            pagina.full_clean()
        self.assertIn("texto_alternativo_portada", error.exception.message_dict)

    def test_solo_admite_iconos_de_la_lista(self):
        with self.assertRaises(ValidationError) as error:
            ValorMarca(titulo="x", descripcion="x", icono="Inventado").full_clean()
        self.assertIn("icono", error.exception.message_dict)

    def test_solo_una_persona_destacada(self):
        MiembroEquipo.objects.create(nombre="A", cargo="x", es_destacado=True)
        with self.assertRaisesMessage(ValidationError, "Ya hay otra persona destacada"):
            MiembroEquipo(nombre="B", cargo="x", es_destacado=True).full_clean()


@override_settings(
    FRONTEND_REVALIDACION_URL="http://frontend/api/revalidar", REVALIDACION_SECRETO="s"
)
class RevalidacionTests(TestCase):
    def comprobar(self, accion):
        with (
            mock.patch("apps.core.revalidacion.threading.Thread") as hilo,
            self.captureOnCommitCallbacks(execute=True),
        ):
            accion()
        self.assertEqual(
            hilo.call_args.kwargs["args"], ("http://frontend/api/revalidar", "s", ["nosotros"])
        )

    def test_guardar_y_borrar_revalidan(self):
        valor = ValorMarca(titulo="x", descripcion="x")
        self.comprobar(PaginaNosotros(titulo="Nosotros").save)
        self.comprobar(valor.save)
        self.comprobar(valor.delete)
