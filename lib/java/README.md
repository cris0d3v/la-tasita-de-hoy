# Cliente Java 17

Sin dependencias externas: incluye un parser JSON minimo para el esquema fijo del snapshot.

```java
BcvSnapshot snapshot = BcvScraper.getSnapshot();
BigDecimal usd = BcvScraper.getUsdRate(null);
BcvScraper.refresh();
```

Compilar y probar desde la raiz del repo:

```bash
javac --release 17 -d out $(find lib/java/src -name '*.java')
java -cp out dev.bcv.scraper.BcvScraperTest
```

En PowerShell:

```powershell
$out = Join-Path $env:TEMP 'bcv-java-out'
javac --release 17 -d $out (Get-ChildItem -Recurse lib/java/src -Filter *.java).FullName
java -cp $out dev.bcv.scraper.BcvScraperTest
```
