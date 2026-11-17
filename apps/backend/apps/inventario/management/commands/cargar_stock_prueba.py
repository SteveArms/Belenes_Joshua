from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.catalogo import services as catalogo
from apps.inventario import services

MOTIVO = "Stock de prueba"

# Slugs de los productos que crea catalogo/cargar_datos_prueba.
PRODUCTOS_DE_PRUEBA = [
    "pesebre-colonial-arequipeno",
    "pesebre-andino-de-piedra",
    "portal-de-belen-en-sillar",
    "pesebre-rustico-de-madera",
    "pesebre-retablo-ayacuchano",
    "pesebre-edicion-navidad-pasada",
    "casa-colonial-con-balcon",
    "casa-de-adobe-con-techo-de-teja",
    "molino-de-piedra",
    "pozo-de-agua-con-techito",
    "pino-frondoso",
    "cipres-para-pesebre",
    "olivo-en-miniatura",
    "palmera-datilera",
    "palmera-doble",
    "vinedo-con-parras",
    "vinedo-en-terrazas",
    "puente-de-piedra",
    "cerco-de-madera-x10",
    "fogata-con-luz-led",
    "musgo-natural-preservado-200-g",
    "establo-descontinuado",
]

AGOTADAS = {
    ("casa-colonial-con-balcon", "Nro 2"),
    ("pozo-de-agua-con-techito", "Nro 0"),
    ("vinedo-en-terrazas", "Único"),
}

STOCK_BAJO = {
    ("casa-de-adobe-con-techo-de-teja", "Nro 1"): 2,
    ("pesebre-colonial-arequipeno", "Nro 2"): 1,
    ("pino-frondoso", "Nro 0"): 3,
    ("fogata-con-luz-led", "Único"): 2,
}


def _cantidad_objetivo(slug, variante, indice):
    clave = (slug, variante)
    if clave in AGOTADAS:
        return 0
    if clave in STOCK_BAJO:
        return STOCK_BAJO[clave]
    return 8 + (indice * 7) % 18


class Command(BaseCommand):
    help = (
        "Asigna stock a las variantes de los productos de prueba del catálogo: la mayoría con "
        "stock normal, algunas con stock bajo y otras agotadas. Usa registrar_entrada y solo "
        "suma lo que falte, así que se puede ejecutar varias veces sin duplicar."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        variantes_por_producto = catalogo.obtener_variantes_por_slug_producto(PRODUCTOS_DE_PRUEBA)
        if not variantes_por_producto:
            raise CommandError(
                "No hay productos de prueba. Cárgalos primero con "
                "'python manage.py cargar_datos_prueba'."
            )

        variantes = [
            (slug, variante)
            for slug in PRODUCTOS_DE_PRUEBA
            for variante in variantes_por_producto.get(slug, [])
        ]
        actuales = services.obtener_stock_multiple([variante.id for _, variante in variantes])
        resumen = {"entradas": 0, "agotadas": 0, "bajo": 0}

        for indice, (slug, variante) in enumerate(variantes):
            objetivo = _cantidad_objetivo(slug, variante.nombre, indice)
            resumen["agotadas"] += objetivo == 0
            resumen["bajo"] += (slug, variante.nombre) in STOCK_BAJO
            # Solo suma lo que falte: nunca descuenta stock ya cargado.
            faltante = objetivo - actuales[variante.id]
            if faltante > 0:
                services.registrar_entrada(variante.id, faltante, MOTIVO)
                resumen["entradas"] += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Stock de prueba listo para {len(variantes)} variantes: "
                f"{resumen['entradas']} entradas nuevas, {resumen['bajo']} con stock bajo y "
                f"{resumen['agotadas']} agotadas."
            )
        )
