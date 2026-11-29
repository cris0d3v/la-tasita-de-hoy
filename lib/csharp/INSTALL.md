# Instalar el cliente C#

No hay paquete publicado en NuGet: se añade como referencia de proyecto local.

```bash
dotnet add MiApp.csproj reference ../BCV-SCRAPER/lib/csharp/BcvScraper/BcvScraper.csproj
```

Sin paquetes NuGet adicionales; destino `net8.0`.

```csharp
using BcvScraper;

var usd = Bcv.GetUsdRate();
Bcv.Refresh();
```

Leer no requiere Python. Para `Refresh()`, define `BCV_CORE` si el repo no está junto al proyecto.
