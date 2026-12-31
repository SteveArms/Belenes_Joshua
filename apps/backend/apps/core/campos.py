from cloudinary.forms import CloudinaryFileField
from cloudinary.models import CloudinaryField
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile

EXTENSIONES_IMAGEN = (".jpg", ".jpeg", ".png", ".webp")
TAMANO_MAXIMO_IMAGEN = 5 * 1024 * 1024


def validar_archivo_imagen(archivo):
    if not isinstance(archivo, UploadedFile):
        return
    if not archivo.name.lower().endswith(EXTENSIONES_IMAGEN):
        raise ValidationError(
            "Formato no permitido. Sube una imagen JPG, JPEG, PNG o WEBP.",
            code="formato_imagen",
        )
    if archivo.size > TAMANO_MAXIMO_IMAGEN:
        raise ValidationError("La imagen pesa más de 5 MB.", code="tamano_imagen")


class CampoArchivoImagen(CloudinaryFileField):
    def to_python(self, value):
        validar_archivo_imagen(value)
        return super().to_python(value)


class CampoImagenCloudinary(CloudinaryField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("default_form_class", CampoArchivoImagen)
        super().__init__(*args, **kwargs)

    def from_db_value(self, value, *args, **kwargs):
        return "" if value == "" else super().from_db_value(value, *args, **kwargs)

    def to_python(self, value):
        return "" if value == "" else super().to_python(value)
