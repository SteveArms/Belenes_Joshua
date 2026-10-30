# Frontend · Belenes Joshua

Next.js (App Router) + TypeScript + Tailwind CSS. Usa siempre **pnpm**.

```bash
cp .env.example .env.local      # NEXT_PUBLIC_API_URL apunta al backend de Django
pnpm --filter frontend dev      # desde la raíz del repo → http://localhost:3000
pnpm --filter frontend lint
```

- `src/app/`: rutas.
- `src/components/ui/`: componentes base reutilizables.
- `src/components/layout/`: Header y Footer.
- `src/lib/api/`: cliente HTTP centralizado (`cliente.ts`); no uses `fetch` directamente en componentes.
- `src/types/`: tipos de las respuestas de la API.
