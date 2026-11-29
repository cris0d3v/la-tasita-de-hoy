# API Kotlin

Archivos: [`BcvScraper.kt`](../../lib/kotlin/src/main/kotlin/dev/bcv/scraper/BcvScraper.kt) y [`Json.kt`](../../lib/kotlin/src/main/kotlin/dev/bcv/scraper/Json.kt). Paquete `dev.bcv.scraper:la-tasita-de-hoy-kotlin` 1.0.0, Kotlin 2.2.20 + stdlib, sin dependencias externas para JSON.

```kotlin
import dev.bcv.scraper.BcvScraper

val snapshot: BcvSnapshot? = BcvScraper.getSnapshot()
val usd: BigDecimal? = BcvScraper.getUsdRate()
val eur: BigDecimal? = BcvScraper.getRate("eur")
val fecha: String? = BcvScraper.getValueDate()
val actualizado: BcvSnapshot = BcvScraper.refresh()
```

## Firmas exactas

```kotlin
object BcvScraper {
    fun getSnapshot(file: File? = null): BcvSnapshot?
    fun getRate(code: String, file: File? = null): BigDecimal?
    fun getUsdRate(file: File? = null): BigDecimal?
    fun getValueDate(file: File? = null): String?
    fun refresh(file: File? = null): BcvSnapshot
}
```

```kotlin
data class BcvSnapshot(
    val schemaVersion: Int,
    val source: String,
    val fetchedAt: String,
    val valueDate: String,
    val currency: String,
    val unit: String,
    val rates: Map<String, BigDecimal>,
)
```

## Flujo del código

- `cacheFile(explicit)` usa el `File` pasado, `BCV_CACHE_FILE`, `BCV_CACHE_DIR` o `~/.bcv-scraper/cache`, con regex `bcv-\d{4}-\d{2}-\d{2}\.json` y orden descendente.
- `convert(value)` exige un `Map`, `schemaVersion == 1`, la URL exacta, cinco tasas `BigDecimal > 0` y campos de texto válidos; usa `require`/`error`.
- `parents()` genera la secuencia desde `File(".").absoluteFile`; `findCore()` busca `core/bcv_core.py` en esa secuencia, salvo que esté `BCV_CORE`.
- `refresh(file)`: con `BCV_FETCH_COMMAND` lo parte por `Regex("\\s+")`; si no, ejecuta `<BCV_PYTHON|python3> <core> refresh` con `inheritIO()`. Devuelve `getSnapshot(file)` o lanza `error("no hay snapshot tras refresh")`.

## Instalación

```bash
mvn -f lib/kotlin/pom.xml install
```

El POM usa `kotlin-maven-plugin`, `dokka-maven-plugin` y `central-publishing-maven-plugin`; `maven.compiler.release` no aplica aquí, la versión de Kotlin se fija en `kotlin.version`.

## Notas

- A diferencia de Java, `getUsdRate()` no necesita argumento.
- `getRate` aplica `uppercase()`.
- La precisión es `BigDecimal`, igual que en Java y C#.
