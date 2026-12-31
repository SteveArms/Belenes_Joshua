# Belenes Joshua

Tienda en línea de pesebres y decoración navideña hechos a mano en Arequipa, Perú, con un panel de gestión propio para el taller.

**Next.js · React · TypeScript · Tailwind CSS · Django · PostgreSQL · Redis · Cloudinary · Docker**

> **Estado: en desarrollo.** El flujo de compra y el panel funcionan en local. Los productos, precios, pedidos e imágenes de las capturas son de prueba.

![Página de inicio de la tienda](docs/capturas/inicio.png)

## Por qué existe

Es un proyecto personal. Analicé cómo venden hoy varios emprendimientos de las ferias navideñas de Arequipa y vi que el de una familia que hace pesebres no tenía una tienda en línea. La construí a partir de sus necesidades:

- Cada pesebre se vende en **varios tamaños**, con precio y stock propios.
- La venta se cierra **por WhatsApp**, así que el pedido queda registrado en la web y se coordina por ese medio.
- Casi toda la demanda llega **en pocas semanas**, por lo que no se puede vender dos veces la última pieza.
- La familia debe poder **cambiar productos, stock y textos** sin tocar el código.

## Qué hace

| Para el cliente | Para el taller |
| --- | --- |
| Catálogo con búsqueda, filtros y orden | Resumen de ventas, pedidos y stock bajo |
| Productos con tamaños, medidas y descuentos | Gestión de productos, tamaños, precios e imagen |
| Carrito como invitado, que se conserva al iniciar sesión | Entradas y ajustes de inventario, con historial de movimientos |
| Pedido con recojo en el local o envío a domicilio | Pedidos con cambios de estado controlados |
| Mensaje de WhatsApp con el detalle del pedido | Clientes y mensajes del formulario de contacto |
| Cuenta con perfil, direcciones e historial de pedidos | Roles de personal y registro de auditoría |

## Capturas

### Tienda

| Catálogo con filtros | Producto con tamaños |
| --- | --- |
| ![Catálogo de productos con filtros por categoría, tamaño y precio](docs/capturas/catalogo.png) | ![Detalle de un pesebre con selector de tamaño, precio y disponibilidad](docs/capturas/producto.png) |
| **Carrito** | **Nosotros, con contenido editable** |
| ![Carrito con cantidades y resumen del pedido](docs/capturas/carrito.png) | ![Portada de la página Nosotros](docs/capturas/nosotros.png) |

### Panel de gestión

| Resumen | Productos |
| --- | --- |
| ![Resumen del panel con ventas, pedidos y stock bajo](docs/capturas/panel-resumen.png) | ![Listado de productos del panel con precio, stock y estado](docs/capturas/panel-productos.png) |
| **Inventario** | **Pedidos** |
| ![Inventario por producto y tamaño, con alertas de stock](docs/capturas/panel-inventario.png) | ![Listado de pedidos con filtros por estado](docs/capturas/panel-pedidos.png) |

### En el móvil

<p>
  <img src="docs/capturas/movil-inicio.png" alt="Inicio en el móvil" width="260">
  <img src="docs/capturas/movil-catalogo.png" alt="Catálogo en el móvil" width="260">
  <img src="docs/capturas/movil-producto.png" alt="Detalle de producto en el móvil" width="260">
</p>

## Arquitectura

```mermaid
flowchart LR
    C[Navegador] --> F[Next.js<br>interfaz]
    F -->|API REST JSON| B[Django REST Framework<br>reglas de negocio]
    C -->|API REST JSON| B
    B --> P[(PostgreSQL)]
    B --> R[(Redis<br>caché y límites)]
    B -->|revalida la caché| F
    C -->|imágenes| I[Cloudinary]
    B -->|sube imágenes| I
```

- **Frontend:** solo presenta datos. Los precios, totales, descuentos y el stock siempre los calcula el backend.
- **Backend:** es un monolito modular. Cada módulo (`catalogo`, `inventario`, `carrito`, `facturacion`…) tiene sus propios modelos y solo se comunica con los demás a través de sus servicios.

## Retos técnicos

- **No vender dos veces la última pieza.** El stock se reserva dentro de una transacción con bloqueo de filas (`select_for_update`). Hay tests con hilos en paralelo que compiten por la última unidad.
- **Precios que no cambian después de comprar.** El pedido guarda una copia del precio, y si no se paga a tiempo, un comando lo vence y libera el stock.
- **Permisos en el servidor.** Hay cuatro roles (administrador, inventario, catálogo y pedidos) y cada endpoint comprueba la capacidad necesaria. Ocultar un botón nunca es la única barrera.
- **Sesiones y abuso.** Los tokens JWT viajan en cookies `httpOnly` con rotación, hay protección CSRF y límites de intentos en login, registro, pedidos y contacto.
- **Páginas rápidas que se actualizan.** Next.js guarda las páginas en caché y Django le avisa cuando cambia un producto o un texto.
- **Accesibilidad.** Navegación con teclado, contraste cuidado, textos alternativos y diseño adaptable desde 320 px.

## Calidad

- **810 tests automáticos:** 711 en el backend y 99 en el frontend.
- **Análisis de código:** Ruff en Python, ESLint y TypeScript en el frontend.
- **Historial ordenado:** ramas por funcionalidad, pull requests y Conventional Commits.

## Tecnologías

| Parte | Herramientas |
| --- | --- |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS 4, Zod, Recharts, Vitest |
| Backend | Python, Django, Django REST Framework, Simple JWT |
| Datos | PostgreSQL 17, Redis 7, Cloudinary |
| Entorno | Docker Compose, pnpm workspaces |

## Próximos pasos

**Para publicarla**
- [ ] Reemplazar las fotos y los datos de prueba por los reales
- [ ] Recuperación de contraseña por correo
- [ ] Páginas de privacidad, términos, soporte y favoritos
- [ ] Libro de Reclamaciones virtual
- [ ] Despliegue con HTTPS e integración continua

**Más adelante**
- [ ] Pago en línea con una pasarela
- [ ] Costo de envío por zona
- [ ] Correos de confirmación y de cambio de estado
- [ ] Tests de extremo a extremo del flujo de compra
- [ ] SEO: sitemap y datos estructurados de producto

## Probarlo en local

Necesitas Docker, Python 3.12 o superior, Node.js 20 o superior, pnpm y una cuenta gratuita de Cloudinary. Los pasos están en la [guía de instalación](docs/INSTALACION.md), y las convenciones del código, en [`AGENTS.md`](AGENTS.md).

## Autor

Desarrollado por [SteveArms](https://github.com/SteveArms).
