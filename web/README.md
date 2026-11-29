# Web de la-tasita-de-hoy

Página pequeña hecha con Astro. Muestra el snapshot de `data/example-snapshot.json` o, si existe, el de `~/.bcv-scraper/cache/` (también respeta `BCV_CACHE_FILE` y `BCV_CACHE_DIR`). **No hace peticiones al BCV.**

```bash
cd web
npm install
npm run dev
```

Para generar el sitio estático:

```bash
npm run build
npm run preview
```

El resultado queda en `web/dist/`.
