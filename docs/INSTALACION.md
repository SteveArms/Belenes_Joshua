# Instalación y configuración

Guía para levantar Belenes Joshua en local. La presentación del proyecto está en el [README](../README.md).

## Cómo levantar el proyecto

### Requisitos

- [Git](https://git-scm.com/)
- [Docker](https://www.docker.com/) con Docker Compose (para PostgreSQL y Redis)
- [Python](https://www.python.org/) 3.12 o superior
- [Node.js](https://nodejs.org/) 20 o superior y [pnpm](https://pnpm.io/) 11 (`npm install -g pnpm` o `corepack enable`)

### Pasos

Los comandos se ejecutan desde la raíz del repositorio salvo que se indique otra carpeta.

**1. Clonar el repositorio**

```bash
git clone https://github.com/SteveArms/Belenes_Joshua.git
cd Belenes_Joshua
```

**2. Levantar PostgreSQL y Redis**

```bash
docker compose up -d
```

La base de datos queda expuesta en el puerto **5433** del host (no en el 5432) y Redis en el **6380** (no en el 6379), para no chocar con instalaciones locales. Los dos contenedores forman el proyecto `belenes_joshua` en Docker.

**3. Crear el entorno virtual e instalar dependencias del backend**

```bash
cd apps/backend
python -m venv .venv
```

Actívalo según tu sistema:

| Sistema | Comando |
| --- | --- |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (Git Bash) | `source .venv/Scripts/activate` |
| macOS / Linux | `source .venv/bin/activate` |

```bash
pip install -r requirements-dev.txt   # dependencias del proyecto + Ruff (linter)
```

En producción basta con `requirements.txt`.

**4. Copiar los archivos de variables de entorno**

```bash
cp .env.example .env                                   # en apps/backend
cp ../frontend/.env.example ../frontend/.env.local
```

En PowerShell usa `copy` en lugar de `cp`. Después, cambia `SECRET_KEY` en `apps/backend/.env` por una clave propia:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Rellena también las variables de Cloudinary en el backend y en el frontend (ver [Cloudinary](#cloudinary)); sin ellas Django no arranca.

**5. Aplicar las migraciones**

```bash
python manage.py migrate
cd ../..
```

**6. Instalar las dependencias de JavaScript**

```bash
pnpm install
```

**7. Levantar frontend y backend juntos**

```bash
pnpm dev
```

`pnpm dev` usa el Python de `apps/backend/.venv` automáticamente, así que no hace falta activar el entorno virtual en esa terminal.

### Comprobar que funciona

| Qué | URL |
| --- | --- |
| Tienda | http://localhost:3000 |
| Panel de gestión (requiere una cuenta del personal) | http://localhost:3000/panel |
| Admin de Django | http://localhost:8000/admin/ |
| API: debe responder `{"estado": "ok"}` | http://localhost:8000/api/health/ |
| Sistema de diseño (temporal) | http://localhost:3000/design-system |

### Datos de prueba

Desde `apps/backend`, con el entorno virtual activo:

```bash
python manage.py cargar_datos_prueba --imagenes-relleno   # categorías y productos; sube imágenes de relleno a tu Cloudinary
python manage.py cargar_stock_prueba                      # stock normal, bajo y agotado
python manage.py cargar_contenido_nosotros                # textos de la página Nosotros
python manage.py createsuperuser                          # cuenta para el admin de Django
python manage.py asignar_rol <email> administrador        # da acceso al panel a una cuenta existente
```

### Otros comandos

```bash
pnpm dev:frontend                  # solo Next.js
pnpm dev:backend                   # solo Django
pnpm --filter frontend lint        # linter del frontend
pnpm --filter frontend test        # tests del frontend
cd apps/backend && python manage.py check   # chequeo de Django (con el venv activo)
cd apps/backend && ruff check .             # linter del backend (con el venv activo)
cd apps/backend && python manage.py test    # tests del backend (con el venv activo; --keepdb reutiliza la BD de tests)
docker compose down                # detener PostgreSQL y Redis (los datos de PostgreSQL se conservan)
```

## Redis

Django usa Redis como caché compartida por todos sus procesos. La necesitan los límites de intentos (login, registro, pedidos y carrito) y la caché de la configuración de la tienda: si cada proceso tuviera la suya, los límites se multiplicarían por el número de procesos y un cambio en la configuración no llegaría a todos.

| Variable (`apps/backend/.env`) | Valor en desarrollo |
| --- | --- |
| `REDIS_URL` | `redis://127.0.0.1:6380/0` |

Si `REDIS_URL` está vacía, cada proceso usa su propia memoria. Sirve para desarrollo con `runserver`, pero no en producción: `python manage.py check --deploy` lo avisa con `core.W001`. Los tests no necesitan Redis.

Redis solo guarda caché: el stock, las reservas y los pedidos siguen en PostgreSQL.

## Cloudinary

Las imágenes (catálogo e imágenes base de la interfaz) se guardan y se sirven desde Cloudinary.

1. Crea una cuenta gratuita en [cloudinary.com](https://cloudinary.com/users/register_free).
2. En *Settings > API Keys* copia el *Cloud name*, la *API Key* y el *API Secret*.
3. Configura las variables:

| Archivo | Variables |
| --- | --- |
| `apps/backend/.env` | `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` |
| `apps/frontend/.env.local` | `NEXT_PUBLIC_CLOUDINARY_CLOUD_NAME` (el mismo cloud name) |

El API Secret solo va en el backend; nunca en una variable `NEXT_PUBLIC_`.

Para subir imágenes base de la interfaz a `belenes-joshua/base/` (se registran en `apps/backend/datos/imagenes_base.json`):

```bash
cd apps/backend
python manage.py subir_imagenes_base <carpeta> --simular   # muestra qué haría
python manage.py subir_imagenes_base <carpeta>             # sube las que no existan
```
