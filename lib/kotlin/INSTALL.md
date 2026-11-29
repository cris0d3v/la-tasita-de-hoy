# Instalar el cliente Kotlin

No hay artefacto publicado en Maven Central: se instala en el repositorio local con Maven.

```bash
mvn -f ../BCV-SCRAPER/lib/kotlin/pom.xml install
```

Luego, en el `pom.xml` de tu aplicación:

```xml
<dependency>
  <groupId>dev.bcv.scraper</groupId>
  <artifactId>la-tasita-de-hoy-kotlin</artifactId>
  <version>1.0.0</version>
</dependency>
```

La única dependencia es `kotlin-stdlib`. El compilador `kotlinc` del equipo validó el código, pero Maven no está instalado aquí, así que el comando `mvn install` no se pudo probar.

```kotlin
val usd = BcvScraper.getUsdRate()
BcvScraper.refresh()
```

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` si el repo no está junto al proyecto.
