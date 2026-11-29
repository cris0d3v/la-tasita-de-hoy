# API Java

Archivos: [`BcvScraper.java`](../../lib/java/src/main/java/dev/bcv/scraper/BcvScraper.java), [`BcvSnapshot.java`](../../lib/java/src/main/java/dev/bcv/scraper/BcvSnapshot.java) y [`Json.java`](../../lib/java/src/main/java/dev/bcv/scraper/Json.java). Paquete `dev.bcv.scraper:la-tasita-de-hoy` 1.0.0, Java 17, sin dependencias externas (parser JSON mínimo incluido).

```java
import dev.bcv.scraper.BcvScraper;
import dev.bcv.scraper.BcvSnapshot;
import java.math.BigDecimal;
import java.nio.file.Path;

BcvSnapshot snapshot = BcvScraper.getSnapshot();
BigDecimal usd = BcvScraper.getUsdRate(null);
BigDecimal eur = BcvScraper.getRate("eur", Path.of("snapshot.json"));
String fecha = BcvScraper.getValueDate(null);
BcvSnapshot actualizado = BcvScraper.refresh();
```

## Firmas exactas

```java
public static BcvSnapshot getSnapshot()
public static BcvSnapshot getSnapshot(Path file)
public static BigDecimal getRate(String code)
public static BigDecimal getRate(String code, Path file)
public static BigDecimal getUsdRate(Path file)
public static String getValueDate(Path file)
public static BcvSnapshot refresh()
```

`BcvSnapshot` es un `record` con `schemaVersion`, `source`, `fetchedAt`, `valueDate`, `currency`, `unit` y `Map<String, BigDecimal> rates`.

## Flujo del código

- `cacheFile(Path explicit)` prioriza el argumento, `BCV_CACHE_FILE`, `BCV_CACHE_DIR` o `~/.bcv-scraper/cache`; filtra `bcv-\d{4}-\d{2}-\d{2}\.json` y ordena inverso.
- `convert(Object)` valida `schemaVersion == 1`, `source`, que `rates` sea un mapa de 5 entradas, que cada valor sea `BigDecimal` con `signum() > 0`, y que `fetchedAt`, `valueDate`, `currency` y `unit` sean cadenas. Errores -> `IllegalArgumentException`.
- `findCore()` recorre 10 niveles desde `user.dir`; `BCV_CORE` lo sustituye.
- `refresh()`: si hay `BCV_FETCH_COMMAND`, lo divide con `split("\\s+")` y lo lanza con `inheritIO()`; si no, ejecuta `<BCV_PYTHON|python3> <core> refresh`. Devuelve `getSnapshot()` o `IllegalStateException` si no hay snapshot. `InterruptedException` restaura el flag de interrupción.

## Instalación

```bash
mvn -f lib/java/pom.xml install
```

El POM apunta a Sonatype Central (`central-publishing-maven-plugin`) para publicación futura, con `maven-source-plugin` y `maven-javadoc-plugin`.

## Notas

- No hay sobrecarga `getUsdRate()` sin argumentos en Java: pasa `null` para usar la caché por defecto.
- `getRate` convierte a mayúsculas con `toUpperCase()` (locale por defecto).
- Códigos desconocidos -> `null`; snapshot no encontrado -> `null`.
