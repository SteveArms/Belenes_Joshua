# AGENTS.md

Guía para agentes de IA (y personas) que trabajan en este repositorio.
Léela completa antes de hacer cambios.

## 1. Qué es este proyecto

Tienda en línea de **productos navideños** (adornos, árboles, luces, regalos, decoración, etc.).
Los usuarios navegan el catálogo, agregan productos al carrito y realizan compras.

Arquitectura **cliente-servidor** desacoplada:

```
[ CLIENTE ]                                    [ SERVIDOR ]
Next.js (React)  <--- HTTP / API REST JSON --->  Django (Python) + PostgreSQL
```

- **Frontend (`apps/frontend`)**: Next.js. Solo presenta la UI, maneja navegación y captura acciones del usuario. **No contiene reglas de negocio.**
- **Backend (`apps/backend`)**: Django como **monolito modular**. Procesa reglas de negocio, valida seguridad y gestiona datos.
- **Base de datos**: PostgreSQL, compartida por todas las apps de Django.
- **Monorepo**: gestionado con **pnpm** (workspaces) para el frontend y los scripts raíz. El backend usa su propio gestor de Python (pip/poetry).

## 2. Estructura del repositorio

```
mi-proyecto/
├── apps/
│   ├── frontend/              # Next.js (pnpm)
│   └── backend/               # Django (Python)
│       ├── manage.py
│       ├── config/            # settings, urls raíz, wsgi/asgi
│       └── apps/              # Módulos de negocio (Django apps)
│           ├── usuarios/      # Registro, login, perfiles, direcciones
│           ├── catalogo/      # Productos, categorías navideñas, imágenes
│           ├── inventario/    # Stock y disponibilidad
│           ├── carrito/       # Carrito de compras
│           ├── facturacion/   # Pedidos, pagos, comprobantes
│           ├── auditoria/     # Registro de acciones del personal (no importa a ningún módulo)
│           ├── contacto/      # Mensajes del formulario de contacto
│           ├── contenido/     # Textos e imágenes editables de la web (página Nosotros)
│           └── panel/         # API del panel (/api/panel/): solo vistas que combinan services; sin modelos
├── package.json               # Scripts raíz de pnpm
└── pnpm-workspace.yaml
```

> Si creas un módulo nuevo, va dentro de `apps/backend/apps/` y debe seguir las reglas de la sección 4.

## 3. Comandos

Ajusta estos comandos si el `package.json` raíz define otros nombres; ese archivo es la fuente de verdad.

### Raíz (pnpm)
```bash
pnpm install              # Instala dependencias JS del workspace
pnpm dev                  # Arranca frontend y backend juntos (si está definido)
```

### Frontend
```bash
pnpm --filter frontend dev       # Servidor de desarrollo
pnpm --filter frontend build     # Build de producción
pnpm --filter frontend lint      # Linter
pnpm --filter frontend test      # Tests
```

### Backend
```bash
cd apps/backend
python manage.py runserver                # Servidor de desarrollo
python manage.py makemigrations <app>     # Crear migraciones de una app
python manage.py migrate                  # Aplicar migraciones
python manage.py test                     # Tests (o pytest si está configurado)
```

Usa **siempre pnpm** para JavaScript. No uses `npm` ni `yarn` ni generes `package-lock.json` o `yarn.lock`.

## 4. Reglas del monolito modular (backend)

Estas reglas son la razón de ser de la arquitectura. No las rompas.

1. **Cada app es un módulo aislado.** Tiene sus propios `models`, `views`, `serializers`, `urls`, `services` y `tests`.
2. **Ninguna app importa modelos de otra app.** Prohibido, por ejemplo, `from apps.inventario.models import Stock` dentro de `facturacion`.
3. **La comunicación entre módulos pasa por una interfaz pública**, ubicada en `services.py` (o `api.py`) de cada app. Ejemplo:
   ```python
   # apps/facturacion/services.py
   from apps.inventario.services import verificar_stock, descontar_stock
   ```
4. **Las vistas son delgadas.** La lógica de negocio vive en `services.py`, no en vistas ni serializers.
5. **Relaciones entre módulos:** evita `ForeignKey` cruzados entre apps cuando sea posible; prefiere guardar el ID y resolverlo vía el servicio del otro módulo. Si un FK cruzado es inevitable, documéntalo en el PR.
   - **Caso del usuario:** aunque `AUTH_USER_MODEL = "usuarios.Usuario"`, los demás módulos (carrito, facturación…) **no** usan `ForeignKey(settings.AUTH_USER_MODEL)`. Guardan `usuario_id = models.PositiveBigIntegerField(db_index=True)`, lo toman de `request.user.pk` en la vista y, si necesitan sus datos, llaman a `apps.usuarios.services.obtener_usuario_por_id` u `obtener_direccion`, que devuelven dataclasses en vez de instancias del ORM.
6. **Una app no escribe en las tablas de otra.** Si `facturacion` necesita descontar stock, llama a `inventario.services`, nunca hace `UPDATE` directo.
7. Diseña cada módulo pensando en que **podría extraerse a un microservicio** en el futuro.

## 5. Convenciones de la API

- Todas las rutas bajo `/api/<modulo>/...` (ej. `/api/catalogo/productos/`, `/api/facturacion/crear/`).
- Respuestas en **JSON**. Errores con código HTTP correcto y cuerpo consistente:
  ```json
  { "error": "stock_insuficiente", "detalle": "Solo quedan 2 unidades de 'Esfera roja 8cm'." }
  ```
- La API debe ser **agnóstica del cliente**: no asumas que solo la consume Next.js (en el futuro puede haber app móvil).
- Valida todo en el backend, aunque el frontend ya haya validado.
- Precios: usa `DecimalField` en Django, nunca `float`. Moneda definida en settings.
- Paginación en listados de productos.

## 6. Convenciones del frontend

- Next.js solo consume la API; **no accede a la base de datos** ni duplica reglas de negocio (precios, descuentos, stock se calculan en el backend).
- Centraliza las llamadas HTTP en un cliente/servicio de API (ej. `src/lib/api/`), no hagas `fetch` disperso por los componentes.
- La URL del backend se lee de una variable de entorno (ej. `NEXT_PUBLIC_API_URL`), nunca hardcodeada.
- Usa TypeScript con tipos para las respuestas de la API.
- Mantén la temática navideña coherente en estilos, pero prioriza accesibilidad (contraste, textos alternativos en imágenes de productos).

## 7. Dominio: reglas de negocio de la tienda navideña

- **Categorías:** dos niveles como máximo (`Categoria.padre`). Las principales son **Pesebres** y **Complementos**. Complementos tiene las subcategorías **Árboles**, **Palmeras**, **Viñedos**, **Casas para villa** y **Otros complementos**. Filtrar por una principal incluye los productos de sus subcategorías. Las categorías destacadas en Inicio pueden ser principales o subcategorías.
- **Variantes por tamaño:** cada producto se vende en uno o varios tamaños numerados (Nro 0, Nro 1, Nro 2…), modelados como `VarianteProducto`. **El precio y el precio anterior viven en la variante, no en el producto.** Un producto sin tamaños tiene una sola variante "Único". Todo producto activo necesita al menos una variante activa; si no la tiene, no aparece en el catálogo. La imagen es del producto, no de la variante: **cada producto tiene una sola imagen** (`Producto.imagen` con su `texto_alternativo`, obligatorio si hay imagen), sin galería. En la API pública llega como `imagen`; en el panel se sube o reemplaza, se edita el texto y se quita en `/api/panel/catalogo/productos/<id>/imagen/`.
- **Siempre el id de la variante:** inventario, carrito y pedidos trabajan con `variante_id`, nunca solo con el id del producto. El stock es por variante. Para leer precio, SKU y producto se usa `apps.catalogo.services.obtener_variante_por_id`.
- **Stock:** no se puede confirmar un pedido si no hay stock suficiente. La verificación y el descuento de stock deben ser atómicos (`transaction.atomic`, `select_for_update`) para evitar sobreventa en picos de demanda.
- **Temporada:** los productos pueden tener disponibilidad por temporada (ej. activos de noviembre a enero). Respeta esos campos al listar.
- **Pedidos:** un pedido confirmado no se modifica; se cancela o se genera uno nuevo.
- **Precios:** el precio del pedido se congela al momento de la compra (se guarda en la línea del pedido, no se lee del producto después).

## 8. Seguridad

- Nunca subas secretos. Usa `.env` (ignorado por git) y mantén un `.env.example` actualizado.
- `DEBUG=False` en producción; `ALLOWED_HOSTS` y CORS restringidos al dominio del frontend.
- No registres en logs datos de pago ni contraseñas.
- Los datos de tarjeta **no se almacenan** en nuestra base de datos; se delegan a la pasarela de pagos.

### Roles de gestión

Son grupos de Django creados por las migraciones de roles de `usuarios` (desde `0002_roles`), definidos en `apps/usuarios/roles.py`. Se asignan con `python manage.py asignar_rol <email> <administrador|inventario|catalogo|pedidos>`, que además marca al usuario como staff.

| Rol | Puede |
| --- | --- |
| Administrador | Todo el admin de la tienda: catálogo, inventario, usuarios, pedidos y configuración de la tienda. No puede darse permisos de superusuario. |
| Encargado de inventario | Ver productos y variantes sin editarlos; ver y gestionar el stock (entradas y ajustes), en el admin y en `/api/inventario/`. |
| Encargado de catálogo | Crear y editar categorías, productos, variantes e imágenes, y el contenido de Nosotros (sin borrar). Ver el stock solo en lectura. |
| Encargado de pedidos | Ver los pedidos y cambiar su estado desde el admin. No puede borrarlos ni editar sus datos. Ver y atender los mensajes de contacto. |

- **Los permisos siempre se revisan en el backend**: en el admin con los permisos de Django y en la API con clases de permiso, por ejemplo `inventario.permisos.GestionaInventario`. Ocultar un botón en el frontend no protege nada.
- **Panel propio (`/panel`):** usa el mismo login que los clientes. `GET /api/usuarios/yo/` devuelve `es_personal`, `roles` y `capacidades` (`catalogo.gestionar`, `inventario.gestionar`, `pedidos.gestionar`, `clientes.ver`, `contacto.gestionar`); el mapeo de grupos a capacidades vive en `usuarios/services.py` y el Administrador las tiene todas. En la API se protege con `usuarios.permisos.TieneCapacidad("<capacidad>")` (o `EsPersonal` para cualquier miembro del personal). Sus endpoints viven en `apps/panel`, que no tiene modelos ni lógica propia: llama a los `services.py` de cada módulo. Ningún endpoint público cambia `is_staff`, grupos ni roles.
- **Catálogo desde el panel:** la lógica está en `catalogo/services.py` (sección "Gestión del catálogo desde el panel"). Los productos no se borran desde la API, solo se desactivan. Tras cada cambio el backend llama a `POST /api/revalidar` del frontend (`FRONTEND_REVALIDACION_URL` y `REVALIDACION_SECRETO`, el mismo secreto en los dos `.env`), que revalida la etiqueta de caché `catalogo`.
- **Contacto:** el formulario público (`POST /api/contacto/mensajes/`) exige CSRF y tiene dos defensas antispam: el campo trampa `sitio_web` (si llega lleno se responde 201 igual que a una persona, pero no se guarda) y un límite de mensajes por IP (`contacto_ip`, 3 por hora por defecto con `CONTACTO_LIMITE_POR_IP`; se cuenta en la caché, Redis si hay `REDIS_URL`). La IP sale de `auditoria.services.ip_de`, que respeta `NUM_PROXIES`: no lo subas por encima de los proxies reales o se podrá falsear `X-Forwarded-For`. Los mensajes se atienden en `/panel/mensajes` con `contacto.gestionar` (Administrador y Encargado de pedidos); abrir uno nuevo lo pasa a "en atención".
- **Datos de contacto de la tienda:** teléfono, correo, redes sociales, mapa (enlace de "Insertar un mapa" de Google Maps) y enlace del botón "Abrir en Google Maps" (`url_google_maps`, de "Compartir > Copiar enlace") se editan en `ConfiguracionTienda` desde el admin, junto al WhatsApp, la dirección y el horario. Lo que se deja vacío no aparece en `/contacto`; sin `url_google_maps`, el botón busca la dirección del local. Al guardar se revalida la etiqueta de caché `configuracion` del frontend; sin `FRONTEND_REVALIDACION_URL` y `REVALIDACION_SECRETO` los cambios tardan hasta 5 minutos en verse.
- **Contenido de Nosotros:** se edita en el admin (módulo `contenido`) y se lee en `GET /api/contenido/nosotros/`, que responde 404 mientras la página no tenga título. `PaginaNosotros` es un registro único; valores, pasos, materiales, cifras y equipo son listas con `orden` y `activo`. Los íconos salen de `ICONOS` en `contenido/models.py` (nombres de lucide-react). Cada cambio revalida la etiqueta `nosotros` y queda en auditoría. `python manage.py cargar_contenido_nosotros` crea el contenido inicial sin tocar lo que ya existe. En el frontend, `/nosotros` arma cada sección en `components/nosotros/` y oculta las que no tienen contenido activo; un ícono nuevo se agrega también en `IconoContenido.tsx` y `types/contenido.ts`.
- **Imágenes:** el campo `CampoImagenCloudinary` y su validación (JPG, PNG o WEBP de hasta 5 MB) viven en `apps/core/campos.py`.
- **Auditoría:** las acciones del personal se guardan con `apps.auditoria.services.registrar(...)`; ya lo hacen el login del personal, `facturacion.services.cambiar_estado`, `contacto.services.cambiar_estado` y las entradas, ajustes y cambios de mínimo de `inventario.services`. `RegistroAuditoria` es de solo lectura para todos.
- `MovimientoInventario` y `ReservaStock` son de solo lectura para todos, incluido el superusuario. En los pedidos, las líneas y el historial también; el estado solo cambia con `facturacion.services.cambiar_estado`.
- Si cambian los roles, edita `roles.py` y crea una migración nueva que vuelva a llamar a `sincronizar_roles`.

## 9. Tests y calidad

- Todo cambio en `services.py` debe venir con tests.
- Tests de cada módulo en su propia carpeta `tests/` dentro de la app.
- Antes de dar un cambio por terminado: tests pasan, linters sin errores, migraciones generadas y aplicadas.
- Las migraciones se versionan; no edites migraciones ya aplicadas en otros entornos.

## 10. Estilo de código

- **Python:** PEP 8, formateo con Black/Ruff si están configurados. Nombres de dominio en español (coherente con los módulos existentes).
- **TypeScript:** ESLint + Prettier del proyecto.
- Commits descriptivos, idealmente con Conventional Commits (`feat(catalogo): ...`, `fix(facturacion): ...`).

## 11. Qué NO hacer

- No mezclar lógica de negocio en el frontend.
- No importar modelos entre apps de Django.
- No cambiar de gestor de paquetes (pnpm es obligatorio para JS).
- No agregar dependencias pesadas sin justificarlo.
- No modificar `config/settings` de forma que afecte a todos los módulos sin explicarlo.
