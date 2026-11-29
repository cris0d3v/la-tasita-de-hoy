# Documentación técnica

Esta carpeta explica **cómo está armado el proyecto** y **qué código sigue cada API**. El contrato de datos es el mismo para todos los lenguajes; cada cliente es una implementación delgada de ese contrato.

## Índice

| Documento | Contenido |
| --- | --- |
| [Arquitectura](arquitectura.md) | Componentes, flujo de datos, reglas de red/caché, variables de entorno y la web. |
| [Contrato de datos](contrato-datos.md) | Esquema del snapshot, validación y rutas de caché. |
| [Patrón común de las APIs](api/README.md) | El código que repiten todas las APIs y las diferencias de tipos. |
| [Python](api/python.md) · [JS/TS](api/javascript.md) · [C#](api/csharp.md) · [Java](api/java.md) · [Kotlin](api/kotlin.md) | Clientes compilados o interpretados con API directa. |
| [PowerShell](api/powershell.md) · [Bash/cmd](api/bash.md) · [Rust](api/rust.md) · [Go](api/go.md) | Clientes con convenciones propias de firma o retorno. |
| [PHP](api/php.md) · [Laravel](api/laravel.md) | Cliente PHP y su integración con el framework. |
| [Pruebas](pruebas.md) | Comandos de verificación por lenguaje, sin consultas al BCV. |

## Idea central

```text
BCV  ──(un único GET por día / ventana)──>  core/bcv_core.py
                                                   │
                                                   ▼
                                    ~/.bcv-scraper/cache/bcv-AAAA-MM-DD.json
                                                   │
                     ┌─────────────────────────────┼─────────────────────────────┐
                     ▼                             ▼                             ▼
             lib/python                       lib/js ... lib/go           web/ (solo en build)
             (solo lee)                       (solo leen)                 (solo en build)
```

Ninguna librería cliente hace HTTP. Si necesitas actualizar, `refresh()` delega en el descargador único, que es el que decide si corresponde consultar.

Para instalar o publicar, consulta el [README principal](../README.md); para el detalle de los paquetes publicados y pendientes, ver [arquitectura](arquitectura.md#estado-de-publicación).
