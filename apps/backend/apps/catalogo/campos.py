# Las migraciones de catálogo importan el campo desde aquí; no borrar.
from apps.core.campos import (
    EXTENSIONES_IMAGEN,
    TAMANO_MAXIMO_IMAGEN,
    CampoArchivoImagen,
    CampoImagenCloudinary,
    validar_archivo_imagen,
)

__all__ = [
    "EXTENSIONES_IMAGEN",
    "TAMANO_MAXIMO_IMAGEN",
    "CampoArchivoImagen",
    "CampoImagenCloudinary",
    "validar_archivo_imagen",
]
