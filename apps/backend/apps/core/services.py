import json
from dataclasses import dataclass
from pathlib import Path

import cloudinary.api
import cloudinary.exceptions
import cloudinary.uploader
from django.conf import settings

CARPETA_CLOUDINARY = "belenes-joshua/base"
EXTENSIONES_PERMITIDAS = (".jpg", ".jpeg", ".png", ".webp")
TAMANO_MAXIMO = 5 * 1024 * 1024
RUTA_REGISTRO = settings.BASE_DIR / "datos" / "imagenes_base.json"

SUBIDA = "subida"
OMITIDA = "omitida"
FALLIDA = "fallida"


@dataclass(frozen=True)
class ResultadoImagen:
    nombre: str
    public_id: str
    estado: str
    detalle: str = ""
    url: str | None = None


def _mensaje_seguro(error):
    mensaje = str(error)
    for clave in ("API_KEY", "API_SECRET"):
        valor = settings.CLOUDINARY_STORAGE.get(clave)
        if valor:
            mensaje = mensaje.replace(valor, "***")
    return mensaje


def _motivo_rechazo(archivo):
    if archivo.suffix.lower() not in EXTENSIONES_PERMITIDAS:
        return f"formato no permitido ({archivo.suffix or 'sin extensión'})"
    tamano = archivo.stat().st_size
    if tamano > TAMANO_MAXIMO:
        return f"pesa {tamano / 1024 / 1024:.1f} MB (máximo 5 MB)"
    return None


def _url_existente(public_id):
    try:
        return cloudinary.api.resource(public_id)["secure_url"]
    except cloudinary.exceptions.NotFound:
        return None


def subir_imagenes_base(carpeta, simular=False):
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        raise NotADirectoryError(f"No existe la carpeta {carpeta}.")

    resultados = []
    public_ids_usados = set()

    for archivo in sorted(ruta for ruta in carpeta.iterdir() if ruta.is_file()):
        public_id = f"{CARPETA_CLOUDINARY}/{archivo.stem}"
        motivo = _motivo_rechazo(archivo)
        if motivo is None and public_id in public_ids_usados:
            motivo = "otro archivo de la carpeta ya usa este public_id"
        if motivo:
            resultados.append(ResultadoImagen(archivo.name, public_id, OMITIDA, motivo))
            continue
        public_ids_usados.add(public_id)

        try:
            url = _url_existente(public_id)
            if url:
                resultados.append(
                    ResultadoImagen(
                        archivo.name, public_id, OMITIDA, "ya existe en Cloudinary", url
                    )
                )
            elif simular:
                resultados.append(ResultadoImagen(archivo.name, public_id, SUBIDA))
            else:
                respuesta = cloudinary.uploader.upload(
                    str(archivo),
                    public_id=public_id,
                    asset_folder=CARPETA_CLOUDINARY,
                    overwrite=False,
                    resource_type="image",
                )
                resultados.append(
                    ResultadoImagen(archivo.name, public_id, SUBIDA, url=respuesta["secure_url"])
                )
        except (cloudinary.exceptions.Error, OSError) as error:
            resultados.append(
                ResultadoImagen(archivo.name, public_id, FALLIDA, _mensaje_seguro(error))
            )

    return resultados


def guardar_registro(resultados, ruta=None):
    ruta = Path(ruta or RUTA_REGISTRO)
    registro = {}
    if ruta.exists():
        registro = {
            imagen["public_id"]: imagen for imagen in json.loads(ruta.read_text(encoding="utf-8"))
        }

    for resultado in resultados:
        if resultado.url:
            registro[resultado.public_id] = {
                "nombre": resultado.nombre,
                "public_id": resultado.public_id,
                "url": resultado.url,
            }

    ruta.parent.mkdir(parents=True, exist_ok=True)
    contenido = json.dumps(
        sorted(registro.values(), key=lambda imagen: imagen["public_id"]),
        ensure_ascii=False,
        indent=2,
    )
    ruta.write_text(contenido + "\n", encoding="utf-8")
    return ruta


def obtener_imagenes_base(ruta=None):
    ruta = Path(ruta or RUTA_REGISTRO)
    if not ruta.exists():
        return []
    return json.loads(ruta.read_text(encoding="utf-8"))
