"""Contenido inicial de Nosotros, tomado de los textos ya publicados en la tienda."""

from apps.contenido.models import (
    Cifra,
    MaterialTecnica,
    MiembroEquipo,
    PasoProceso,
    UbicacionCifra,
    ValorMarca,
)

IMAGEN_BASE = "belenes-joshua/base/hero-pesebre"

IMAGEN_PORTADA = {
    "imagen_portada": IMAGEN_BASE,
    "texto_alternativo_portada": (
        "Pesebre artesanal con la Sagrada Familia iluminado con luces cálidas"
    ),
}


def _foto_pendiente(tema):
    return {"imagen": IMAGEN_BASE, "texto_alternativo": f"Foto pendiente: {tema}"}


PAGINA = {
    "antetitulo": "Taller artesanal en Arequipa",
    "titulo": "Pesebres hechos a mano para el nacimiento de tu hogar",
    "subtitulo": (
        "Confeccionamos casitas y estructuras arquitectónicas en poliestireno de alta densidad, "
        "a la medida de tu Sagrada Familia y tus misterios."
    ),
    "cita_destacada": (
        "Armar el nacimiento en el Perú es reunir a abuelos, padres e hijos entre el aroma a "
        "musgo y las casitas iluminadas."
    ),
    "autor_cita": "Maestros Artesanos de Belenes Joshua",
    "antetitulo_historia": "Quiénes somos",
    "titulo_historia": "Nuestra historia",
    "subtitulo_historia": "Un taller dedicado al nacimiento",
    "texto_historia": (
        "Belenes Joshua es un taller artesanal de Arequipa dedicado a los pesebres y las casas "
        "navideñas. Hacemos cada pieza a mano para que armes el nacimiento de tus sueños y des "
        "vida a tu propia villa navideña, Navidad tras Navidad.\n\n"
        "Trabajamos con poliestireno de alta densidad porque permite moldear texturas de sillar, "
        "piedra andina, adobe y madera envejecida en piezas livianas y fáciles de trasladar. "
        "Después tratamos cada pieza con yeso y la pintamos a mano. Junto a los "
        "pesebres encontrarás casas para villa, árboles, palmeras y viñedos para completar el paisaje."
    ),
    "antetitulo_proceso": "Del bloque a tu hogar",
    "titulo_proceso": "Cómo hacemos cada pesebre",
    "descripcion_proceso": (
        "Cada pieza pasa por las manos de nuestros artesanos antes de llegar a tu nacimiento."
    ),
    "antetitulo_valores": "Lo que nos guía",
    "titulo_valores": "Nuestro compromiso artesanal",
    "mision": (
        "Ayudar a las familias a construir con sus propias manos el pueblito donde el Niño Jesús "
        "encuentra su hogar, con piezas artesanales hechas en Arequipa."
    ),
    "titulo_compromiso": "Te ayudamos a elegir",
    "texto_compromiso": (
        "Escríbenos la altura en centímetros de tu San José o Virgen María y te recomendaremos "
        "el tamaño con la proporción adecuada."
    ),
    "antetitulo_equipo": "Las manos del taller",
    "titulo_equipo": "Nuestros maestros artesanos",
    "descripcion_equipo": "Las personas que dan forma y color a cada pesebre.",
    "antetitulo_llamada_accion": "Asesoría directa desde Arequipa",
    "titulo_llamada_accion": "¿Buscas un pesebre para tu misterio navideño?",
    "texto_llamada_accion": (
        "Cuéntanos el tamaño de tus figuras y coordinamos contigo el pesebre, el pago y la entrega."
    ),
    "puntos_llamada_accion": (
        "Envíos a todo el Perú\nRecojo sin costo en el local\nPago con Yape, Plin o transferencia"
    ),
}

VALORES = [
    {
        "titulo": "Hecho a mano",
        "descripcion": "Tallamos y pintamos cada pieza de forma artesanal en nuestro taller.",
        "icono": "Hand",
    },
    {
        "titulo": "Escalas para tus misterios",
        "descripcion": "Proporciones pensadas para acoger imágenes de 10 cm hasta 35 cm.",
        "icono": "Ruler",
    },
    {
        "titulo": "Piezas que perduran",
        "descripcion": "Un material que no se apolilla ni se deforma con el paso de los años.",
        "icono": "ShieldCheck",
    },
    {
        "titulo": "Cuidado hasta tu puerta",
        "descripcion": "Embalamos con protección acolchada para que tu pesebre viaje intacto.",
        "icono": "Package",
    },
]

PASOS = [
    {
        "antetitulo": "Forma",
        "titulo": "Tallado a mano",
        "descripcion": (
            "Tallamos las texturas de sillar, piedra, adobe y madera en la escala de tus figuras."
        ),
        **_foto_pendiente("tallado a mano"),
    },
    {
        "antetitulo": "Acabado",
        "titulo": "Tratamiento con yeso",
        "descripcion": "Tratamos con yeso la pieza tallada para prepararla antes del color.",
        **_foto_pendiente("tratamiento con yeso"),
    },
    {
        "antetitulo": "Color",
        "titulo": "Policromía a mano",
        "descripcion": "Pintamos cada pieza a mano con policromía mate para darle realismo.",
        **_foto_pendiente("policromía a mano"),
    },
    {
        "antetitulo": "Entrega",
        "titulo": "Embalaje y despacho",
        "descripcion": "Protegemos aristas y texturas en cajas reforzadas y coordinamos la entrega.",
        **_foto_pendiente("embalaje y despacho"),
    },
]

MATERIALES = [
    {
        "titulo": "Ligero y fácil de manejar",
        "descripcion": "Sin peso excesivo: ideal para repisas, muebles finos y mesas familiares.",
        "icono": "Feather",
    },
    {
        "titulo": "Resistente a la humedad",
        "descripcion": "El poliestireno de alta densidad es un material inerte que no se apolilla.",
        "icono": "Droplets",
    },
    {
        "antetitulo": "Técnica artesanal",
        "titulo": "Texturas de sillar y piedra",
        "descripcion": "Talladas a mano en bajorrelieve, tratadas con yeso y pintadas en policromía mate.",
        "icono": "Grid3x3",
        **_foto_pendiente("texturas de sillar y piedra"),
    },
]

CIFRAS = [
    {"ubicacion": UbicacionCifra.HISTORIA, "valor": "2008", "etiqueta": "Fundación"},
    {"ubicacion": UbicacionCifra.HISTORIA, "valor": "Arequipa", "etiqueta": "Taller"},
    {
        "ubicacion": UbicacionCifra.HISTORIA,
        "valor": "Pesebres y casas navideñas",
        "etiqueta": "Especialidad",
    },
    {
        "valor": "+500",
        "etiqueta": "Casas navideñas armadas",
        "descripcion": "Piezas que ya son parte de un nacimiento.",
    },
    {
        "valor": "100%",
        "etiqueta": "Acabado artesanal",
        "descripcion": "Cada pieza se talla y se pinta a mano.",
    },
    {
        "valor": "10 a 35 cm",
        "etiqueta": "Altura de las figuras",
        "descripcion": "Escalas para distintos misterios.",
    },
    {
        "valor": "Todo el Perú",
        "etiqueta": "Envíos",
        "descripcion": "Despachamos desde Arequipa.",
    },
]

# Una ficha del taller en conjunto: la tienda no publica nombres de personas.
EQUIPO = [
    {
        "nombre": "Maestros Artesanos de Belenes Joshua",
        "cargo": "Taller artesanal en Arequipa",
        "biografia": (
            "Desde 2008 tallamos, tratamos con yeso y pintamos a mano pesebres y casas navideñas."
        ),
        "es_destacado": True,
        **_foto_pendiente("maestros artesanos del taller"),
    },
]

ELEMENTOS = [
    (ValorMarca, VALORES),
    (PasoProceso, PASOS),
    (MaterialTecnica, MATERIALES),
    (Cifra, CIFRAS),
    (MiembroEquipo, EQUIPO),
]
