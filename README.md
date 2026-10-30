# Belenes Joshua

Tienda en línea de productos navideños: adornos, árboles, luces, regalos y decoración.

Monorepo con arquitectura cliente-servidor desacoplada:

- **Frontend** (`apps/frontend`): Next.js, gestionado con pnpm.
- **Backend** (`apps/backend`): Django (monolito modular) + PostgreSQL.

Consulta [`AGENTS.md`](./AGENTS.md) para la arquitectura, las convenciones y las reglas de negocio.

## Cómo levantar el proyecto

### Backend (Django)

Requisitos: Python 3.12+ y Docker.

```bash
# 1. Base de datos PostgreSQL (puerto 5433 en el host)
docker compose up -d

# 2. Entorno virtual y dependencias
cd apps/backend
python -m venv .venv
.venv\Scripts\activate          # Windows (en macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 3. Variables de entorno: copia el ejemplo y cambia SECRET_KEY
cp .env.example .env

# 4. Migraciones y servidor
python manage.py migrate
python manage.py runserver
```

Comprueba que funciona en http://localhost:8000/api/health/ (debe responder `{"estado": "ok"}`).

### Frontend (Next.js)

> Pendiente: se completará cuando esté configurado el frontend.
