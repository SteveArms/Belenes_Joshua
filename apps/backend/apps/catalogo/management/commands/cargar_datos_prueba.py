from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.catalogo.management import imagenes_relleno
from apps.catalogo.models import Categoria, ImagenProducto, Producto, VarianteProducto
from apps.catalogo.services import NOMBRE_UNICO
from apps.core.services import obtener_imagenes_base

DESCRIPCION_IMAGENES = {
    "belenes-joshua/base/hero-pesebre": (
        "pesebre artesanal con la Sagrada Familia iluminado con luces cálidas"
    ),
}

SLUGS_SEED_ANTERIOR = {
    "productos": [
        "pesebre-ayacuchano-de-retablo",
        "nacimiento-de-ceramica-de-11-piezas",
        "pesebre-de-madera-tallada",
        "nino-manuelito-de-resina-20-cm",
        "portal-de-belen-en-sillar",
        "arbol-pino-alpino-180-m",
        "arbol-nevado-150-m",
        "arbol-de-mesa-60-cm",
        "pie-de-arbol-tejido",
        "arbol-edicion-navidad-pasada",
        "guirnalda-led-calida-10-m",
        "cortina-de-luces-3-2-m",
        "luces-solares-para-jardin",
        "estrella-luminosa-para-punta",
        "proyector-de-copos-de-nieve",
        "set-de-12-esferas-rojas-8-cm",
        "esferas-doradas-de-vidrio-x6",
        "angeles-de-tela-andina-x4",
        "corona-navidena-de-pino-45-cm",
        "camino-de-mesa-bordado",
        "centro-de-mesa-con-velas",
        "set-de-6-servilletas-navidenas",
        "portavelas-de-ceramica",
        "mantel-navideno-descontinuado",
    ],
    "categorias": ["arboles-de-navidad", "luces", "adornos", "decoracion-de-mesa"],
}


def _v(nombre, precio, precio_anterior=None, alto=None, ancho=None):
    return {
        "nombre": nombre,
        "precio": Decimal(precio),
        "precio_anterior": Decimal(precio_anterior) if precio_anterior else None,
        "alto_cm": Decimal(alto) if alto else None,
        "ancho_cm": Decimal(ancho) if ancho else None,
    }


def _tamanos(*precios, medidas=None):
    variantes = []
    medidas = medidas or [(None, None)] * len(precios)
    for numero, (precio, (alto, ancho)) in enumerate(zip(precios, medidas, strict=True)):
        precio, anterior = precio if isinstance(precio, tuple) else (precio, None)
        variantes.append(_v(f"Nro {numero}", precio, anterior, alto, ancho))
    return variantes


def _p(nombre, variantes, destacado=False, descripcion="", **extra):
    if isinstance(variantes, str | tuple):
        precio, anterior = variantes if isinstance(variantes, tuple) else (variantes, None)
        variantes = [_v(NOMBRE_UNICO, precio, anterior)]
    return {
        "nombre": nombre,
        "variantes": variantes,
        "es_destacado": destacado,
        "descripcion": descripcion,
        **extra,
    }


MEDIDAS_CASA = [("10", "8"), ("14", "11"), ("20", "16")]
MEDIDAS_ARBOL = [("12", "6"), ("18", "9"), ("25", "12")]

CATALOGO = [
    {
        "nombre": "Pesebres",
        "descripcion": "Estructuras artesanales para el nacimiento, en varias escalas.",
        "destacada": True,
        "productos": [
            _p(
                "Pesebre colonial arequipeño",
                _tamanos(
                    "149.90",
                    ("219.90", "259.90"),
                    "329.90",
                    medidas=[("30", "40"), ("40", "55"), ("55", "75")],
                ),
                destacado=True,
                descripcion="Arcos de sillar y techos de teja inspirados en las casonas del centro "
                "histórico. No incluye figuras.",
            ),
            _p(
                "Pesebre andino de piedra",
                [
                    _v("Nro 1", "189.90", alto="35", ancho="45"),
                    _v("Nro 2", "279.90", alto="50", ancho="65"),
                ],
                destacado=True,
                descripcion="Muros de piedra pircada y techo de ichu, como las casas del valle del "
                "Colca.",
            ),
            _p(
                "Portal de Belén en sillar",
                "219.00",
                destacado=True,
                descripcion="Portal tallado en sillar arequipeño, para figuras de hasta 15 cm.",
            ),
            _p(
                "Pesebre rústico de madera",
                [
                    _v("Nro 0", "99.90", "119.90", "25", "35"),
                    _v("Nro 1", "159.90", None, "35", "50"),
                ],
                destacado=True,
                descripcion="Establo de madera envejecida con pesebrera y escalera.",
            ),
            _p(
                "Pesebre retablo ayacuchano",
                ("189.90", "229.90"),
                descripcion="Retablo de dos pisos pintado a mano por artesanos de Ayacucho.",
            ),
            _p(
                "Pesebre edición Navidad pasada",
                "199.90",
                descripcion="Modelo de la campaña anterior, fuera de temporada.",
                fuera_de_temporada=True,
            ),
        ],
    },
    {
        "nombre": "Complementos",
        "descripcion": "Casas, árboles y detalles para ambientar todo el nacimiento.",
        "destacada": False,
        "productos": [],
        "subcategorias": [
            {
                "nombre": "Casas para villa",
                "descripcion": "Casitas para armar el pueblo de Belén alrededor del portal.",
                "destacada": True,
                "productos": [
                    _p(
                        "Casa colonial con balcón",
                        _tamanos("39.90", "59.90", "89.90", medidas=MEDIDAS_CASA),
                        destacado=True,
                        descripcion="Fachada encalada con balcón de madera tallada y puerta en arco.",
                    ),
                    _p(
                        "Casa de adobe con techo de teja",
                        _tamanos("34.90", ("52.90", "64.90"), "79.90", medidas=MEDIDAS_CASA),
                        descripcion="Muros de adobe, techo de teja a dos aguas y ventana con reja.",
                    ),
                    _p(
                        "Molino de piedra",
                        _tamanos("44.90", "69.90", "99.90", medidas=MEDIDAS_CASA),
                        descripcion="Molino con rueda de madera y canal para agua.",
                    ),
                    _p(
                        "Pozo de agua con techito",
                        _tamanos("24.90", "36.90", "54.90"),
                        descripcion="Pozo de piedra con roldana, balde y techito de teja.",
                    ),
                ],
            },
            {
                "nombre": "Árboles",
                "descripcion": "Árboles en miniatura para dar profundidad al paisaje.",
                "destacada": True,
                "productos": [
                    _p(
                        "Pino frondoso",
                        _tamanos("9.90", "14.90", "22.90", medidas=MEDIDAS_ARBOL),
                        destacado=True,
                        descripcion="Copa tupida de color verde bosque sobre base de madera.",
                    ),
                    _p(
                        "Ciprés para pesebre",
                        [
                            _v("Nro 1", "12.90", alto="18", ancho="5"),
                            _v("Nro 2", "19.90", alto="25", ancho="7"),
                        ],
                        descripcion="Ciprés esbelto para marcar caminos y entradas.",
                    ),
                    _p(
                        "Olivo en miniatura",
                        "18.90",
                        descripcion="Tronco retorcido y hojas plateadas, como los olivos de Belén.",
                    ),
                ],
            },
            {
                "nombre": "Palmeras",
                "descripcion": "Palmeras para el ambiente de Palestina.",
                "destacada": True,
                "productos": [
                    _p(
                        "Palmera datilera",
                        _tamanos("11.90", "17.90", ("26.90", "32.90"), medidas=MEDIDAS_ARBOL),
                        destacado=True,
                        descripcion="Tronco texturizado y hojas flexibles con racimos de dátiles.",
                    ),
                    _p(
                        "Palmera doble",
                        [_v("Nro 1", "24.90"), _v("Nro 2", "34.90")],
                        descripcion="Dos palmeras de distinta altura sobre una misma base.",
                    ),
                ],
            },
            {
                "nombre": "Viñedos",
                "descripcion": "Parras y viñedos para los campos del nacimiento.",
                "destacada": True,
                "productos": [
                    _p(
                        "Viñedo con parras",
                        "29.90",
                        destacado=True,
                        descripcion="Hileras de parras con racimos de uva sobre base de tierra.",
                    ),
                    _p(
                        "Viñedo en terrazas",
                        ("44.90", "54.90"),
                        descripcion="Tres terrazas de cultivo con muro de piedra.",
                    ),
                ],
            },
            {
                "nombre": "Otros complementos",
                "descripcion": "Puentes, cercos, fogatas y musgo para completar el escenario.",
                "destacada": False,
                "productos": [
                    _p(
                        "Puente de piedra",
                        "27.90",
                        descripcion="Puente de un arco para cruzar el río del nacimiento.",
                    ),
                    _p(
                        "Cerco de madera x10",
                        "14.90",
                        descripcion="Diez tramos de cerco rústico para corrales y caminos.",
                    ),
                    _p(
                        "Fogata con luz LED",
                        ("22.90", "26.90"),
                        descripcion="Leños con luz LED parpadeante, funciona con pilas.",
                    ),
                    _p(
                        "Musgo natural preservado 200 g",
                        "12.90",
                        descripcion="Musgo verde preservado para cubrir la base del nacimiento.",
                    ),
                    _p(
                        "Establo descontinuado",
                        "49.90",
                        descripcion="Modelo retirado de la venta.",
                        activo=False,
                    ),
                ],
            },
        ],
    },
]


IMAGENES_EXTRA_POR_PRODUCTO = 4


def _categorias_planas():
    for datos in CATALOGO:
        yield datos, None
        for sub in datos.get("subcategorias", []):
            yield sub, datos


def _public_id(imagen):
    return getattr(imagen, "public_id", imagen) or ""


def _texto_alternativo(public_id, producto):
    descripcion = DESCRIPCION_IMAGENES.get(public_id)
    if descripcion:
        return f"Imagen de referencia para {producto}: {descripcion}"
    return f"Imagen de referencia para {producto}"


class Command(BaseCommand):
    help = (
        "Carga las categorías reales (Pesebres y Complementos con sus subcategorías) y productos "
        "de prueba con variantes por tamaño, usando las imágenes ya subidas a Cloudinary "
        "(datos/imagenes_base.json). Solo sube imágenes con --imagenes-relleno. Se puede ejecutar "
        "varias veces: actualiza los datos por slug sin duplicarlos."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Borra antes las categorías y productos de prueba (solo los de este comando).",
        )
        parser.add_argument(
            "--imagenes-relleno",
            action="store_true",
            help=(
                "Genera una imagen de relleno con el nombre de cada categoría y producto y la sube "
                "a Cloudinary (no sobrescribe las que ya existen). Sin esta opción se reutilizan "
                "las imágenes base y se conservan las de relleno ya asignadas."
            ),
        )

    @transaction.atomic
    def handle(self, *args, **options):
        relleno = options["imagenes_relleno"]
        imagenes = [imagen["public_id"] for imagen in obtener_imagenes_base()]
        if not imagenes and not relleno:
            raise CommandError(
                "No hay imágenes base registradas. Súbelas primero con "
                "'python manage.py subir_imagenes_base <carpeta>'."
            )

        if options["limpiar"]:
            self._limpiar()

        hoy = timezone.localdate()
        resumen = {"categorias": 0, "productos": 0, "variantes": 0, "imagenes": 0}
        categorias = {}
        principales = []
        indice = 0

        for orden, (datos, padre) in enumerate(_categorias_planas(), start=1):
            slug_categoria = slugify(datos["nombre"])
            imagen_categoria = _public_id(
                Categoria.objects.filter(slug=slug_categoria)
                .values_list("imagen", flat=True)
                .first()
            )
            if relleno:
                imagen_categoria = imagenes_relleno.subir(
                    imagenes_relleno.CARPETA_CATEGORIAS,
                    slug_categoria,
                    datos["nombre"],
                    imagenes_relleno.COLORES[(orden - 1) % len(imagenes_relleno.COLORES)],
                    ancho=1200,
                )
                resumen["imagenes"] += 1
            elif not imagenes_relleno.es_relleno(imagen_categoria):
                imagen_categoria = imagenes[(orden - 1) % len(imagenes)]
            categoria, creada = Categoria.objects.update_or_create(
                slug=slug_categoria,
                defaults={
                    "nombre": datos["nombre"],
                    "padre": categorias[padre["nombre"]] if padre else None,
                    "descripcion": datos["descripcion"],
                    "imagen": imagen_categoria,
                    "orden": orden,
                    "es_destacada": datos["destacada"],
                    "activa": True,
                },
            )
            categorias[datos["nombre"]] = categoria
            resumen["categorias"] += creada

            for producto_datos in datos["productos"]:
                producto_datos = dict(producto_datos)
                fuera_de_temporada = producto_datos.pop("fuera_de_temporada", False)
                variantes = producto_datos.pop("variantes")
                producto, creado = Producto.objects.update_or_create(
                    slug=slugify(producto_datos["nombre"]),
                    defaults={
                        "activo": True,
                        **producto_datos,
                        "categoria": categoria,
                        "disponible_desde": hoy - timedelta(days=400)
                        if fuera_de_temporada
                        else None,
                        "disponible_hasta": hoy - timedelta(days=30)
                        if fuera_de_temporada
                        else None,
                    },
                )
                resumen["productos"] += creado

                producto.variantes.exclude(nombre__in=[v["nombre"] for v in variantes]).delete()
                for orden_variante, variante in enumerate(variantes):
                    _, creada_variante = VarianteProducto.objects.update_or_create(
                        producto=producto,
                        nombre=variante["nombre"],
                        defaults={**variante, "orden": orden_variante, "activa": True},
                    )
                    resumen["variantes"] += creada_variante

                principal = producto.imagenes.filter(es_principal=True).first()
                if relleno:
                    imagen = imagenes_relleno.subir(
                        imagenes_relleno.CARPETA_PRODUCTOS,
                        producto.slug,
                        producto.nombre,
                        imagenes_relleno.COLORES[indice % len(imagenes_relleno.COLORES)],
                    )
                    texto = f"Imagen de prueba con el nombre de {producto.nombre}"
                    resumen["imagenes"] += 1
                elif principal and imagenes_relleno.es_relleno(_public_id(principal.imagen)):
                    imagen, texto = principal.imagen, principal.texto_alternativo
                else:
                    imagen = imagenes[indice % len(imagenes)]
                    texto = _texto_alternativo(imagen, producto.nombre)
                ImagenProducto.objects.update_or_create(
                    producto=producto,
                    es_principal=True,
                    defaults={"imagen": imagen, "texto_alternativo": texto, "orden": 0},
                )
                principales.append((producto, imagen, texto))
                indice += 1

        resumen["galeria"] = self._asignar_galerias(principales)

        total_categorias = sum(1 for _ in _categorias_planas())
        total_productos = sum(len(datos["productos"]) for datos, _ in _categorias_planas())
        self.stdout.write(
            self.style.SUCCESS(
                f"Datos de prueba listos: {total_categorias} categorías ({resumen['categorias']} "
                f"nuevas), {total_productos} productos ({resumen['productos']} nuevos) y "
                f"{resumen['variantes']} variantes nuevas, con {len(imagenes)} imagen(es) base"
                f" y {resumen['imagenes']} imagen(es) de relleno subidas o reutilizadas."
                f" Galerías: {resumen['galeria']} imagen(es) adicionales ya subidas."
            )
        )

    def _asignar_galerias(self, principales):
        total = 0
        for posicion, (producto, propia, _) in enumerate(principales):
            extras = {}
            for salto in range(1, len(principales)):
                if len(extras) == IMAGENES_EXTRA_POR_PRODUCTO:
                    break
                _, imagen, texto = principales[(posicion + salto) % len(principales)]
                if _public_id(imagen) != _public_id(propia):
                    extras.setdefault(_public_id(imagen), (imagen, texto))
            for orden, (imagen, texto) in enumerate(extras.values(), start=1):
                ImagenProducto.objects.update_or_create(
                    producto=producto,
                    es_principal=False,
                    orden=orden,
                    defaults={"imagen": imagen, "texto_alternativo": texto},
                )
            producto.imagenes.filter(
                es_principal=False,
                orden__in=range(len(extras) + 1, IMAGENES_EXTRA_POR_PRODUCTO + 1),
            ).delete()
            total += len(extras)
        return total

    def _limpiar(self):
        slugs_productos = [
            slugify(producto["nombre"])
            for datos, _ in _categorias_planas()
            for producto in datos["productos"]
        ] + SLUGS_SEED_ANTERIOR["productos"]
        slugs_categorias = [
            slugify(datos["nombre"]) for datos, _ in _categorias_planas()
        ] + SLUGS_SEED_ANTERIOR["categorias"]

        _, productos = Producto.objects.filter(slug__in=slugs_productos).delete()
        candidatas = Categoria.objects.filter(slug__in=slugs_categorias).exclude(
            productos__isnull=False
        )
        _, subcategorias = candidatas.filter(padre__isnull=False).delete()
        _, principales = candidatas.filter(padre__isnull=True, subcategorias__isnull=True).delete()
        borradas = subcategorias.get("catalogo.Categoria", 0) + principales.get(
            "catalogo.Categoria", 0
        )
        self.stdout.write(
            f"Limpieza: {productos.get('catalogo.Producto', 0)} productos y "
            f"{borradas} categorías de prueba borrados."
        )
