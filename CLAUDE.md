# CLAUDE.md

Instrucciones para Claude Code en este repositorio.

Las reglas generales del proyecto (arquitectura, estructura, comandos, convenciones y reglas de negocio) están en `AGENTS.md`, que se importa aquí para no duplicar información:

@AGENTS.md

---

## Instrucciones específicas para Claude

### Antes de cambiar código
- Identifica primero **en qué lado** va el cambio: frontend (`apps/frontend`) o backend (`apps/backend`). Si es una funcionalidad completa, normalmente toca ambos: primero el endpoint en Django, luego el consumo en Next.js.
- En el backend, identifica **qué módulo** (app de Django) es dueño de la funcionalidad. Si dudas entre dos, pregunta antes de implementar.
- Para cambios grandes (nuevo módulo, cambios en modelos, flujo de compra), propón un plan breve antes de escribir código.

### Al trabajar en el backend
- Revisa el `services.py` del módulo antes de escribir lógica nueva; puede que ya exista lo que necesitas.
- Si necesitas datos de otro módulo, usa su `services.py`. Si la función no existe, créala en ese módulo en lugar de importar sus modelos.
- Después de modificar modelos: ejecuta `python manage.py makemigrations <app>` y revisa la migración generada.
- Cualquier operación que toque stock o pedidos debe ir dentro de `transaction.atomic`.

### Al trabajar en el frontend
- Usa `pnpm` siempre (nunca `npm` ni `yarn`).
- Reutiliza el cliente de API existente; si agregas un endpoint nuevo, añade su tipo TypeScript.
- No calcules precios, totales ni descuentos en el cliente: muéstralos tal como los devuelve la API.

### Verificación antes de terminar
1. Ejecuta los tests del módulo o paquete que cambiaste.
2. Ejecuta el linter correspondiente.
3. Si cambiaste la API, confirma que el frontend sigue funcionando con la nueva respuesta.
4. Resume qué cambiaste, en qué módulos y si quedan migraciones o variables de entorno nuevas por configurar.

### Límites
- No leas ni modifiques archivos `.env` con secretos reales; usa `.env.example`.
- No ejecutes comandos destructivos sobre la base de datos (`flush`, borrar migraciones, `DROP`) sin confirmación explícita.
- No instales dependencias nuevas sin mencionarlo y justificarlo.
- Responde y comenta el código en **español**, coherente con el resto del proyecto.
