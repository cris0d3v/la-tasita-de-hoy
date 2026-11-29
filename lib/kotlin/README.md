# Cliente Kotlin

Sin dependencias externas: incluye un parser JSON minimo para el esquema fijo del snapshot.

```kotlin
val snapshot = BcvScraper.getSnapshot()
val usd = BcvScraper.getUsdRate()
BcvScraper.refresh()
```

Compilar y probar desde la raiz del repo con el `kotlinc` del IDE:

```powershell
$kc = 'C:\Program Files\JetBrains\IntelliJ IDEA Community Edition 2025.2.6.2\plugins\Kotlin\kotlinc\bin\kotlinc.bat'
$out = Join-Path $env:TEMP 'bcv-kotlin-out'
& $kc -d $out (Get-ChildItem -Recurse lib/kotlin/src -Filter *.kt).FullName
```
