# Instalar y empaquetar el cliente Kotlin

El artefacto Maven `dev.bcv.scraper:la-tasita-de-hoy-kotlin` es independiente: el `pom.xml` compila solo `src/main/kotlin`, sin referencias a otras carpetas del repositorio.

## Desde el repositorio local

```bash
mvn -f ../la-tasita-de-hoy/lib/kotlin/pom.xml install
```

Luego, en el `pom.xml` de tu aplicación:

```xml
<dependency>
  <groupId>dev.bcv.scraper</groupId>
  <artifactId>la-tasita-de-hoy-kotlin</artifactId>
  <version>1.0.0</version>
</dependency>
```

La única dependencia es `kotlin-stdlib`. El compilador `kotlinc` del equipo validó el código, pero Maven no está instalado aquí, así que los comandos `mvn` no se pudieron probar localmente.

```kotlin
val usd = BcvScraper.getUsdRate()
BcvScraper.refresh()
```

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` si el repo no está junto al proyecto.

## Generar el artefacto local

Desde la raíz del repo:

```bash
mvn -f lib/kotlin/pom.xml clean package
```

El JAR queda en `lib/kotlin/target/la-tasita-de-hoy-kotlin-1.0.0.jar`, con JAR de fuentes y Javadoc (Dokka) exigidos por Maven Central. Para instalarlo en el repositorio local:

```bash
mvn -f lib/kotlin/pom.xml install
```

## Publicar en Maven Central

Requisitos previos: cuenta en Central Portal, namespace `dev.bcv.scraper` verificado y un par de claves GPG. Configura `~/.m2/settings.xml` con el servidor `central` que usa el plugin:

```xml
<settings>
  <servers>
    <server>
      <id>central</id>
      <username>TU_TOKEN_DE_CENTRAL_PORTAL</username>
      <password>TU_TOKEN_DE_CENTRAL_PORTAL</password>
    </server>
  </servers>
  <profiles>
    <profile>
      <id>gpg</id>
      <activation><activeByDefault>true</activeByDefault></activation>
      <properties>
        <gpg.passphrase>TU_PASSPHRASE</gpg.passphrase>
      </properties>
    </profile>
  </profiles>
</settings>
```

Firma y sube el bundle:

```bash
gpg --list-keys
mvn -f lib/kotlin/pom.xml clean deploy -Dgpg.passphrase=TU_PASSPHRASE
```

`central-publishing-maven-plugin` envía el bundle a Central Portal; la publicación efectiva se confirma en su panel web. Para probar antes:

```bash
mvn -f lib/kotlin/pom.xml clean verify
```
