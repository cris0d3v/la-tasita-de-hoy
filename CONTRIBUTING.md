# Contribuir

Gracias por ayudar a mejorar `la-tasita-de-hoy`. Este proyecto es independiente del BCV: las contribuciones deben respetar el contrato de datos, la regla de una sola consulta y el carácter no oficial del proyecto.

## Antes de empezar

- Abre un issue describiendo el cambio propuesto si afecta al parser, a la caché o a la API pública.
- No consultes al BCV mientras desarrollas: usa el snapshot de ejemplo [`data/example-snapshot.json`](data/example-snapshot.json) y la fixture HTML [`tests/fixtures/bcv_home_2026-11-30.html`](tests/fixtures/bcv_home_2026-11-30.html).
- Lee la [arquitectura](docs/arquitectura.md) y el [contrato de datos](docs/contrato-datos.md). Todo cliente debe implementar la misma API y leer solo la caché local.

## Preparar el entorno

| Parte | Requisito | Comandos |
| --- | --- | --- |
| Core + Python | Python 3.10+ | `python -m unittest discover -s tests/python -v` |
| JS / TS | Node 20+ | `cd lib/js && npm test` |
| Web (Astro) | Node >= 22.23.4 (CI usa 24) | `cd web && npm ci && npm run check && npm run build` |

No necesitas todas las toolchains: trabaja solo en el lenguaje que vayas a cambiar. En Windows, si `npm.ps1` está bloqueado por la política de ejecución, usa `cmd /c "npm run check"` y `cmd /c "npm run build"`. Hay más comandos en [docs/pruebas.md](docs/pruebas.md).

> `npm ci` usa `web/package-lock.json`. Si cambias dependencias, actualiza también ese lockfile; el proyecto mantiene a la vez `pnpm-lock.yaml` para quien use pnpm.

## Reglas del código

- **Un único componente con red:** `core/bcv_core.py`. Las librerías en `lib/` solo leen el snapshot; `refresh()` delega en el descargador. No añadas peticiones HTTP a los clientes.
- **Sin consultas agresivas:** no hay `--force`, ni reintentos repetidos el mismo día. Se respeta `robots.txt`, el `Crawl-delay`, el `User-Agent` honesto, el timeout de 15 s y el límite de 2 MB. Ver [cumplimiento y seguridad](README.md#cumplimiento-y-seguridad).
- **Contrato estable:** el snapshot conserva `schemaVersion: 1`, `source`, `fetchedAt`, `valueDate`, `currency`, `unit` y `rates`. Cualquier cambio de esquema se discute antes en un issue.
- **Caché compartida:** la ruta por defecto es `~/.bcv-scraper/`; no guardes HTML crudo ni credenciales. El estado y el lock se escriben de forma atómica.
- **Web:** los componentes van en `web/src/components/`, los estilos en `web/src/styles/global.css` usando los tokens `--code-*`, `--editor-*` y de tema, sin colores fijos duplicados. La web no consulta al BCV: lee la caché local o el ejemplo en tiempo de build.
- **Documentación:** si cambias una API, actualiza su guía en [`docs/api/`](docs/api/README.md), el README cuando corresponda y las pruebas.

## Ramas y commits

El repositorio agrupa el trabajo por lenguaje (`core/python`, `lib/js`, `lib/webpage`, etc.). Para cambios nuevos crea una rama desde `main` con prefijo: `feat/`, `fix/`, `docs/`, `test/` o `ci/`. No hagas push directo a `main`.

Usa mensajes de commit en estilo Conventional Commits, en español y con imperativo:

```text
fix(core): conservar la caché anterior ante un 429
docs(api): documentar getValueDate en PHP
ci: comprobar la web con Node 24
```

Los commits deben incluir solo el cambio descrito y sus pruebas. No incluyas `node_modules/`, `web/dist/` ni snapshots generados: ya están ignorados.

## Pull requests

1. Ejecuta las pruebas de la parte que tocaste y `npm run check` / `npm run build` si tocaste la web.
2. Describe qué cambiaste, por qué y cómo lo verificaste. Si el cambio afecta al comportamiento de red, explica cómo se mantiene la regla de consulta única.
3. Enlaza el issue relacionado y marca si rompe el contrato de datos (idealmente, no debería).
4. El workflow de [CI](.github/workflows/ci.yml) ejecuta Python, JS/TS y la compilación de la web en cada push y PR. El despliegue a Pages ocurre solo al mergear en `main` mediante [deploy.yml](.github/workflows/deploy.yml).

El merge lo hace el mantenedor. Tras fusionar, el despliegue es automático siempre que Pages esté configurado con **Source: GitHub Actions**.

## Seguridad

No reportes vulnerabilidades en un issue público. Sigue la [política de seguridad](SECURITY.md) para informarlas de forma privada.

## Licencia

Al contribuir aceptas que tus cambios se publican bajo la [licencia MIT](LICENSE) del proyecto.
