# Pruebas

Todas las pruebas son locales: usan [`data/example-snapshot.json`](../data/example-snapshot.json) o la fixture HTML [`tests/fixtures/bcv_home_2026-11-30.html`](../tests/fixtures/bcv_home_2026-11-30.html). Ninguna consulta al BCV.

## Comandos por lenguaje

Desde la raíz del repositorio salvo que se indique lo contrario:

| Lenguaje | Comando | Archivo de prueba |
| --- | --- | --- |
| Core + Python | `python -m unittest discover -s tests/python -v` | [`tests/python/test_bcv_core.py`](../tests/python/test_bcv_core.py) |
| JS / TS | `cd lib/js && npm test` | [`lib/js/index.test.js`](../lib/js/index.test.js), [`types.test.ts`](../lib/js/types.test.ts) |
| C# | `dotnet run --project lib/csharp/tests` | [`lib/csharp/tests/Program.cs`](../lib/csharp/tests/Program.cs) |
| Java | `javac --release 17 -d out $(find lib/java/src -name '*.java')` y `java -cp out dev.bcv.scraper.BcvScraperTest` | [`BcvScraperTest.java`](../lib/java/src/test/java/dev/bcv/scraper/BcvScraperTest.java) |
| Kotlin | `mvn -f lib/kotlin/pom.xml clean verify` o compilar con `kotlinc` según [`lib/kotlin/README.md`](../lib/kotlin/README.md) | [`BcvScraperTest.kt`](../lib/kotlin/src/test/kotlin/dev/bcv/scraper/BcvScraperTest.kt) |
| PowerShell | `pwsh -NoProfile -File lib/powershell/tests/LaTasitaDeHoy.Tests.ps1` | [`LaTasitaDeHoy.Tests.ps1`](../lib/powershell/tests/LaTasitaDeHoy.Tests.ps1) |
| Bash | `bash lib/bash/tests/test_bcv_scraper.sh` | [`test_bcv_scraper.sh`](../lib/bash/tests/test_bcv_scraper.sh) |
| Rust | `cd lib/rust && cargo test` | [`read_snapshot.rs`](../lib/rust/tests/read_snapshot.rs) |
| Go | `cd lib/go && go test ./...` | [`bcv_test.go`](../lib/go/bcv_test.go) |
| PHP | `php lib/php/tests/run.php` | [`lib/php/tests/run.php`](../lib/php/tests/run.php) |
| Laravel | `php lib/laravel/tests/run.php` | [`lib/laravel/tests/run.php`](../lib/laravel/tests/run.php) |
| Web | `cd web && npm run check` y `npm run build` | 4 páginas estáticas generadas en `web/dist/` |

En Windows, si `npm.ps1` está bloqueado por la política de ejecución, usa `cmd /c "npm run check"` y `cmd /c "npm run build"`.

## Qué cubre la suite de Python

- Extracción de las cinco divisas y `valueDate = 2026-11-30` desde la fixture HTML.
- El bloque obsoleto de 2019 se ignora (no aparece `5355.5058` en las tasas).
- Fallo si falta una divisa y si la fecha valor está fuera de ventana.
- Caché, estado, lock, ventanas horarias, `304` y cabeceras condicionales usando `http_get` y `sleep` inyectados.
- Clients de Python: `getSnapshot`, `getRate`, `getUsdRate`, `getValueDate` y delegación de `refresh`.

## Qué cubren las suites de los clientes

Todas comprueban sobre el snapshot de ejemplo:

- `getSnapshot` devuelve datos y `valueDate = 2026-11-30`.
- `getRate("usd")` y `getRate("eur")` devuelven los valores esperados; la conversión a mayúsculas funciona (`usd`).
- Un código desconocido (`XXX`) devuelve el valor «sin datos» de cada lenguaje.
- `getUsdRate` equivale a `getRate("USD")`.
- `getValueDate` devuelve la fecha valor.
- `refresh` delega en un comando falso (`BCV_FETCH_COMMAND=true` o equivalente) sin abrir red, y devuelve un snapshot.

## Estado de verificación

- Verificados en este entorno: Python, JS/TS, web y las pruebas que no requieren toolchains externas.
- No verificados localmente por falta de toolchain: **Rust** (sin `cargo`) y **Go** (sin `go`). Sus pruebas están escritas pero no se ejecutaron aquí.
- Las suites de Java, Kotlin, C#, PowerShell, Bash, PHP y Laravel están disponibles; su ejecución depende de que el equipo tenga instalados `javac`, Maven/kotlinc, .NET 8, PowerShell 7, Bash y PHP respectivamente.
