"""
Configuración de Django para Belenes Joshua.

Todos los valores sensibles o dependientes del entorno se leen desde
variables de entorno (archivo .env en apps/backend/). Ver .env.example.
"""

import sys
from datetime import timedelta
from pathlib import Path

import cloudinary
import environ
from django.core.exceptions import ImproperlyConfigured

from config.cache import configurar_caches

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, []),
    CORS_ALLOWED_ORIGINS=(list, []),
)
# Carga apps/backend/.env si existe; las variables del sistema tienen prioridad.
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")


# Aplicaciones

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "cloudinary_storage",
    "cloudinary",
]

# Módulos de negocio (monolito modular). Ver AGENTS.md, sección 4.
LOCAL_APPS = [
    "apps.core",
    "apps.usuarios",
    "apps.catalogo",
    "apps.inventario",
    "apps.carrito",
    "apps.facturacion",
    "apps.auditoria",
    "apps.contacto",
    "apps.contenido",
    "apps.panel",
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    # CorsMiddleware debe ir antes de CommonMiddleware.
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Base de datos (PostgreSQL). Formato: postgres://usuario:clave@host:puerto/nombre

DATABASES = {
    "default": env.db("DATABASE_URL"),
}


# Caché compartida por todos los procesos: la usan los límites de intentos de DRF y la
# configuración de la tienda. Sin REDIS_URL cada proceso tiene la suya (solo para desarrollo).

CACHES = configurar_caches(env("REDIS_URL", default=""))


# Cambiarlo después de la primera migración exige rehacer la base de datos.
AUTH_USER_MODEL = "usuarios.Usuario"

TEST_RUNNER = "config.test_runner.EjecutorTests"


# Validación de contraseñas

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Internacionalización

LANGUAGE_CODE = "es"
TIME_ZONE = env("TIME_ZONE", default="America/Lima")
USE_I18N = True
USE_TZ = True

# Revalidación de la caché del frontend tras cambios en el catálogo (vacío: desactivada).
FRONTEND_REVALIDACION_URL = env("FRONTEND_REVALIDACION_URL", default="")
REVALIDACION_SECRETO = env("REVALIDACION_SECRETO", default="")

# Moneda de la tienda (los precios se guardan con DecimalField).
MONEDA = env("MONEDA", default="PEN")


# Correo saliente (SMTP). Sin EMAIL_HOST no se envía ningún correo.

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST", default="")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)
EMAIL_TIMEOUT = 10
DEFAULT_FROM_EMAIL = (
    env("DEFAULT_FROM_EMAIL", default="") or EMAIL_HOST_USER or "webmaster@localhost"
)

# Destinatarios del aviso de nuevos mensajes de contacto (vacío: sin aviso).
EMAIL_AVISOS_CONTACTO = [
    email.strip() for email in env.list("EMAIL_AVISOS_CONTACTO", default=[]) if email.strip()
]


# Archivos estáticos

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"

STORAGES = {
    "default": {"BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

CLOUDINARY_STORAGE = {
    "CLOUD_NAME": env("CLOUDINARY_CLOUD_NAME", default=""),
    "API_KEY": env("CLOUDINARY_API_KEY", default=""),
    "API_SECRET": env("CLOUDINARY_API_SECRET", default=""),
}

_cloudinary_faltantes = [
    f"CLOUDINARY_{clave}" for clave, valor in CLOUDINARY_STORAGE.items() if not valor
]
if _cloudinary_faltantes and sys.argv[1:2] != ["test"]:
    raise ImproperlyConfigured(
        "Faltan las credenciales de Cloudinary en apps/backend/.env: "
        f"{', '.join(_cloudinary_faltantes)}. Copia las variables de .env.example y rellénalas "
        "con los datos de tu cuenta (Cloudinary > Settings > API Keys)."
    )

cloudinary.config(
    cloud_name=CLOUDINARY_STORAGE["CLOUD_NAME"],
    api_key=CLOUDINARY_STORAGE["API_KEY"],
    api_secret=CLOUDINARY_STORAGE["API_SECRET"],
    secure=True,
)

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Django REST Framework

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"]
    + (["rest_framework.renderers.BrowsableAPIRenderer"] if DEBUG else []),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.usuarios.authentication.CookieJWTAuthentication"],
    "EXCEPTION_HANDLER": "config.exceptions.manejar_excepcion",
    "DEFAULT_THROTTLE_RATES": {
        "login_ip": env("LOGIN_LIMITE_POR_IP", default="10/min"),
        "login_email": env("LOGIN_LIMITE_POR_EMAIL", default="5/min"),
        "login_personal_minuto": env("LOGIN_PERSONAL_LIMITE_POR_MINUTO", default="3/min"),
        "login_personal_hora": env("LOGIN_PERSONAL_LIMITE_POR_HORA", default="10/hour"),
        "registro_ip": env("REGISTRO_LIMITE_POR_IP", default="10/hour"),
        "cambiar_password": env("CAMBIAR_PASSWORD_LIMITE", default="5/min"),
        "carrito_escritura": env("CARRITO_LIMITE_ESCRITURAS", default="60/min"),
        "pedidos_por_minuto": env("PEDIDOS_LIMITE_POR_MINUTO", default="3/min"),
        "pedidos_por_hora": env("PEDIDOS_LIMITE_POR_HORA", default="10/hour"),
        "contacto_ip": env("CONTACTO_LIMITE_POR_IP", default="3/hour"),
    },
    # Con 0 la IP sale de REMOTE_ADDR. Si se deja en None, DRF confía en X-Forwarded-For
    # y cualquiera podría saltarse el límite por IP enviando ese header falso.
    "NUM_PROXIES": env.int("NUM_PROXIES", default=0),
}


# JWT (djangorestframework-simplejwt)

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=env.int("JWT_ACCESS_TOKEN_MINUTOS", default=15)),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=env.int("JWT_REFRESH_TOKEN_DIAS", default=7)),
    "ROTATE_REFRESH_TOKENS": env.bool("JWT_ROTATE_REFRESH_TOKENS", default=True),
    "BLACKLIST_AFTER_ROTATION": env.bool("JWT_BLACKLIST_AFTER_ROTATION", default=True),
    "UPDATE_LAST_LOGIN": True,
}

# El refresh solo viaja a /api/usuarios/token/ (refresh y logout), no en cada petición.
# "sesion" no lleva secretos: solo avisa al proxy de Next.js de que hay un refresh vigente,
# porque el proxy nunca recibe la cookie de refresh y el access caduca a los 15 minutos.
AUTH_COOKIES = {
    "ACCESS_NOMBRE": "access",
    "ACCESS_PATH": "/",
    "REFRESH_NOMBRE": "refresh",
    "REFRESH_PATH": "/api/usuarios/token/",
    "SESION_NOMBRE": "sesion",
    "SESION_PATH": "/",
    "HTTPONLY": True,
    "SAMESITE": "Lax",
    "SECURE": not DEBUG,
}


# CORS: solo los orígenes del frontend definidos en el entorno.

CORS_ALLOWED_ORIGINS = env("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_CREDENTIALS = True


# CSRF: la cookie csrftoken la lee el frontend y la reenvía en el header X-CSRFToken.

CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SECURE = not DEBUG
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=CORS_ALLOWED_ORIGINS)
