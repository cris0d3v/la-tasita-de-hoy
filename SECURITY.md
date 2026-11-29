# Política de seguridad

Este proyecto es independiente y no oficial; no está afiliado ni respaldado por el Banco Central de Venezuela. Esta política cubre el código de `la-tasita-de-hoy`, no el sitio del BCV ni los servicios de terceros.

## Versiones soportadas

| Estado | Código |
| --- | --- |
| Soportado | El código de la rama `main` y las versiones publicadas más recientes de cada paquete. |
| No soportado | Ramas de trabajo, forks y versiones antiguas ya publicadas. |

Cuando se corrija una vulnerabilidad, se publicará el aviso correspondiente indicando la versión o el commit que la incluye.

## Cómo reportar una vulnerabilidad

Usa el canal privado de GitHub: en la pestaña **Security** del repositorio, **Report a vulnerability** (aviso de seguridad privado). Si esa opción no está disponible, abre un issue **sin detalles técnicos** pidiendo un canal privado.

Incluye, por favor:

- Descripción del problema y del impacto esperado.
- Commit, versión o rama afectada y componente (`core`, un cliente de `lib/`, `web/`, workflows).
- Pasos para reproducirlo o prueba de concepto mínima, sin consultar al BCV.
- Posible mitigación, si se te ocurre alguna.

No publiques la prueba de concepto ni datos sensibles en issues, discusiones, commits ni pull requests.

**Qué esperar:** confirmación de recepción en un plazo de 5 días hábiles, actualizaciones aproximadamente cada 7 días y aviso público coordinado una vez exista una corrección. Si quieres, te acreditamos en el aviso.

## Alcance

Se consideran vulnerabilidades los defectos de seguridad en:

- `core/bcv_core.py`: petición HTTPS al BCV, validación del certificado, parseo del HTML, manejo del estado, el lock y la caché.
- Clientes de `lib/`: lectura del snapshot, rutas de caché y ejecución del comando de actualización (`BCV_CORE` / `BCV_FETCH_COMMAND`).
- `web/`: renderizado del snapshot y de los comandos, tema y metadatos, enlaces bajo la base de GitHub Pages.
- `.github/workflows/`: permisos, artefactos y publicación.

## Fuera de alcance

- El portal del BCV o cualquier servicio externo: reporta allí directamente.
- Vulnerabilidades de dependencias de terceros: deben informarse a su proyecto upstream; aquí solo aplicamos las correcciones que correspondan al usarlas.
- Problemas derivados de configurar horarios frecuentes con `BCV_SCHEDULE_TIMES` o de usar los datos en producción, que son responsabilidad del usuario (ver [regla de oro](README.md#regla-de-oro-control-de-consultas)).
- Reportes que no incluyan impacto o que dependan de modificar el código local del atacante.

## Reglas de seguridad que todo cambio debe preservar

Cualquier corrección o nueva funcionalidad debe mantener estas garantías:

- Hay **un único componente con acceso a red**; los clientes nunca abren HTTP.
- Se respeta `robots.txt` y el `Crawl-delay`; el `User-Agent` es honesto y verificable.
- No hay suplantación de navegador, cookies, login, rotación de IP ni evasión anti-bot.
- HTTPS con verificación de certificado, timeout de 15 s y límite de descarga de 2 MB.
- Ante `403`, `429` o `5xx` se conserva la caché anterior y se reporta el error, sin reintentos agresivos ni `--force`.
- La caché se escribe con `tmp` + `rename` y lock atómico; solo se guardan los datos parseados, nunca el HTML crudo.
- No se almacenan credenciales ni secretos en el repositorio, los snapshots ni los workflows.

La lista completa está en [cumplimiento y seguridad](README.md#cumplimiento-y-seguridad) y en la [arquitectura](docs/arquitectura.md).

## Recomendaciones para quien usa el proyecto

- Define `BCV_FETCH_COMMAND` o `BCV_CORE` solo con rutas y comandos de confianza: `refresh()` los ejecuta en tu equipo.
- No compartas snapshots ni archivos de configuración que contengan rutas o datos privados.
- Verifica siempre la fecha valor devuelta antes de usar las tasas en producción; la fuente oficial es el BCV.

Consulta [CONTRIBUTING.md](CONTRIBUTING.md) para proponer cambios no sensibles.
