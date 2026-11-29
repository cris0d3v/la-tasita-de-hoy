# Patrón común de las APIs

Cada librería en `lib/` es una implementación del mismo contrato. La lógica es deliberadamente repetida y corta: así se puede copiar un solo directorio a otro proyecto sin dependencias shared.

## Funciones obligatorias

| Operación | Significado | Resultado cuando no hay caché |
| --- | --- | --- |
| `getSnapshot(file?)` | Lee y valida el snapshot. | `null` / `None` / `nil` / `Option::None` / cadena vacía. |
| `getRate(code, file?)` | Busca el código en `rates` tras convertirlo a mayúsculas. | `null` / `None` / `0, nil` / vacío. |
| `getUsdRate(file?)` | Atajo de `getRate("USD")`. | Igual que `getRate`. |
| `getValueDate(file?)` | Devuelve `snapshot.valueDate`. | Igual que `getSnapshot`. |
| `refresh()` | Actualiza la caché delegando en el descargador y vuelve a leer. | Error si no aparece un snapshot válido. |

El argumento opcional `file` (o `CacheFile`, o primer parámetro en Bash/Rust) permite forzar una ruta; si se omite, se usa `BCV_CACHE_FILE`, luego `BCV_CACHE_DIR` y finalmente `~/.bcv-scraper/cache/`.

## Código que siguen todas las APIs

```text
1. resolver ruta:
   explícita > BCV_CACHE_FILE > BCV_CACHE_DIR (último bcv-*.json) > ~/.bcv-scraper/cache

2. getSnapshot:
   si no existe archivo -> devolver "sin datos"
   leer JSON -> validar:
       schemaVersion == 1
       source == "https://www.bcv.org.ve/"
       rates contiene USD, EUR, CNY, TRY, RUB y todos > 0
   devolver snapshot

3. getRate(code):
   snapshot = getSnapshot()
   si no hay snapshot -> sin datos
   return snapshot.rates[code.uppercase()] o sin datos

4. refresh():
   si existe BCV_FETCH_COMMAND:
       ejecutarlo
   si no:
       python = BCV_PYTHON o python3/python según SO
       core   = BCV_CORE o buscar core/bcv_core.py hacia arriba
       ejecutar: python core refresh
   si el proceso falla -> error
   return getSnapshot()   (o error si sigue sin haber snapshot)
```

**Ningún cliente contiene `urllib`, `fetch`, `HttpClient`, `WebClient`, `net/http` ni otra llamada de red.** La única excepción es el descargador en `core/bcv_core.py`.

## Cómo se resuelve el descargador

| Lenguaje | Punto de partida para buscar `core/bcv_core.py` |
| --- | --- |
| Python | Directorio del módulo, `BCV_CORE` y directorio de trabajo. |
| JS/TS | Directorio del módulo (`import.meta.url`), hasta 6 niveles. |
| C# | `AppContext.BaseDirectory`, hasta 10 niveles. |
| Java / Go / Rust | Directorio de trabajo (`user.dir` / `os.Getwd` / `current_dir`), hasta 10 niveles. |
| Kotlin | Directorio de trabajo, hacia arriba. |
| PowerShell | `$PSScriptRoot`, hasta 6 niveles. |
| Bash | Directorio del script, hasta 6 niveles. |
| PHP | `__DIR__`, hasta 6 niveles. |
| Laravel | Config `bcv-scraper.core` (por defecto, valor de `BCV_CORE`). |

## Tipos de retorno

| Lenguaje | Snapshot | Tasa | Sin datos | Errores |
| --- | --- | --- | --- | --- |
| Python | `dict` | `float` | `None` | `BcvError` |
| JS/TS | `BcvSnapshot` | `number` | `null` | `Error` |
| C# | `BcvSnapshot` | `decimal` | `null` | `InvalidDataException` / `InvalidOperationException` |
| Java | `BcvSnapshot` (record) | `BigDecimal` | `null` | `UncheckedIOException` / `IllegalArgumentException` |
| Kotlin | `BcvSnapshot` (data class) | `BigDecimal` | `null` | excepción (`error`/`require`) |
| PowerShell | `PSCustomObject` | número JSON | `$null` | `throw` |
| Bash | JSON por `stdout` | texto por `stdout` | cadena vacía | código de salida != 0 |
| Rust | `BcvSnapshot` | `f64` | `None` | `Err(String)` |
| Go | `*Snapshot` | `float64` | `nil` / `0` | `error` |
| PHP | `array` | `float` | `null` | `RuntimeException` |
| Laravel facade | `array` | `float` | `null` | `RuntimeException` de PHP |

## Detalles que cambian entre implementaciones

- **Bash** no devuelve objetos: imprime JSON o texto; `bcv_get_rate` deja la salida vacía para códigos desconocidos.
- **Go** devuelve `0, nil` si no hay snapshot o si el código no existe (no tiene `null` para numéricos).
- **Rust** envuelve todo en `Result<T, String>` y usa `Option` para ausencia.
- **Java/Kotlin/C#** usan tipos decimales exactos porque las tasas del BCV tienen muchas cifras.
- **PHP/Laravel** permiten `configure()`/`config` para inyectar rutas y comandos sin variables de entorno.
- **PowerShell** renombra la API: `Get-BcvSnapshot`, `Get-BcvRate`, `Get-BcvUsdRate`, `Get-BcvValueDate`, `Update-BcvSnapshot`.
