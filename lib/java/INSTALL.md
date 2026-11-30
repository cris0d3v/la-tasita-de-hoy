# Instalar y empaquetar el cliente Java

El artefacto Maven `dev.bcv.scraper:la-tasita-de-hoy` es independiente: el `pom.xml` compila solo `src/main/java`, sin referencias a otras carpetas del repositorio.

## Desde el repositorio local

```bash
mvn -f ../la-tasita-de-hoy/lib/java/pom.xml install
```

Luego, en el `pom.xml` de tu aplicación:

```xml
<dependency>
  <groupId>dev.bcv.scraper</groupId>
  <artifactId>la-tasita-de-hoy</artifactId>
  <version>1.0.0</version>
</dependency>
```

Sin dependencias externas; requiere Java 17+. El compilador `javac` del equipo validó el código, pero Maven no está instalado aquí, así que los comandos `mvn` no se pudieron probar localmente.

```java
BigDecimal usd = BcvScraper.getRate("USD");
BcvScraper.refresh();
```

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` si el repo no está junto al proyecto.

## Generar el artefacto local

Desde la raíz del repo:

```bash
mvn -f lib/java/pom.xml clean package
```

El JAR queda en `lib/java/target/la-tasita-de-hoy-1.0.0.jar`, junto a los JAR de fuentes y Javadoc exigidos por Maven Central. El repositorio local de Maven se actualiza con:

```bash
mvn -f lib/java/pom.xml install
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
mvn -f lib/java/pom.xml clean deploy -Dgpg.passphrase=TU_PASSPHRASE
```

`central-publishing-maven-plugin` envía el bundle a Central Portal; la publicación efectiva se confirma en su panel web. Para probar antes:

```bash
mvn -f lib/java/pom.xml clean verify
```
