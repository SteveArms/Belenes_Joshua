# Modelos del módulo usuarios.
# Regla: no importar modelos de otras apps; usar su services.py.
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.db.models.functions import Lower


def normalizar_email(email):
    """Devuelve el email sin espacios y en minúsculas para evitar duplicados por mayúsculas."""
    return (email or "").strip().lower()


class UsuarioManager(BaseUserManager):
    """Manager que usa el email (y no un username) como identificador."""

    use_in_migrations = True

    def _crear_usuario(self, email, password, **campos_extra):
        if not email:
            raise ValueError("El email es obligatorio.")
        usuario = self.model(email=normalizar_email(email), **campos_extra)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_user(self, email, password=None, **campos_extra):
        campos_extra.setdefault("is_staff", False)
        campos_extra.setdefault("is_superuser", False)
        return self._crear_usuario(email, password, **campos_extra)

    def create_superuser(self, email, password=None, **campos_extra):
        campos_extra.setdefault("is_staff", True)
        campos_extra.setdefault("is_superuser", True)
        if campos_extra.get("is_staff") is not True:
            raise ValueError("Un superusuario debe tener is_staff=True.")
        if campos_extra.get("is_superuser") is not True:
            raise ValueError("Un superusuario debe tener is_superuser=True.")
        return self._crear_usuario(email, password, **campos_extra)

    def get_by_natural_key(self, email):
        # El login no distingue mayúsculas en el email.
        return self.get(email__iexact=normalizar_email(email))


class Usuario(AbstractUser):
    """Usuario de la tienda. Inicia sesión con su email."""

    username = None
    email = models.EmailField(
        "email",
        unique=True,
        error_messages={"unique": "Ya existe una cuenta con este email."},
    )
    telefono = models.CharField("teléfono", max_length=20, blank=True)
    fecha_creacion = models.DateTimeField("fecha de creación", auto_now_add=True)

    USERNAME_FIELD = "email"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UsuarioManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        ordering = ["email"]
        constraints = [
            # Refuerza en la base de datos que el email sea único sin importar mayúsculas.
            models.UniqueConstraint(
                Lower("email"),
                name="usuario_email_unico_sin_mayusculas",
                violation_error_message="Ya existe una cuenta con este email.",
            ),
        ]

    def clean(self):
        super().clean()
        self.email = normalizar_email(self.email)

    def __str__(self):
        return self.email


class Direccion(models.Model):
    """Dirección de envío de un usuario. Solo una puede ser la principal."""

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name="direcciones",
        verbose_name="usuario",
    )
    nombre_destinatario = models.CharField("nombre del destinatario", max_length=150)
    direccion = models.CharField("dirección", max_length=255)
    ciudad = models.CharField("ciudad", max_length=100)
    departamento = models.CharField("departamento", max_length=100)
    referencia = models.CharField("referencia", max_length=255, blank=True)
    telefono = models.CharField("teléfono", max_length=20)
    es_principal = models.BooleanField("dirección principal", default=False)

    class Meta:
        verbose_name = "dirección"
        verbose_name_plural = "direcciones"
        ordering = ["-es_principal", "id"]
        constraints = [
            # Un usuario solo puede tener una dirección principal.
            models.UniqueConstraint(
                fields=["usuario"],
                condition=models.Q(es_principal=True),
                name="direccion_principal_unica_por_usuario",
                violation_error_message="Este usuario ya tiene una dirección principal.",
            ),
        ]

    def __str__(self):
        return f"{self.nombre_destinatario} — {self.direccion}, {self.ciudad}"
