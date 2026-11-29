# API C#

Archivos: [`lib/csharp/BcvScraper/Bcv.cs`](../../lib/csharp/BcvScraper/Bcv.cs) y [`BcvSnapshot.cs`](../../lib/csharp/BcvScraper/BcvSnapshot.cs). Paquete `la-tasita-de-hoy` 0.1.0, .NET 8, `System.Text.Json`, sin paquetes NuGet.

```csharp
using BcvScraper;

BcvSnapshot? snapshot = Bcv.GetSnapshot();
decimal? usd = Bcv.GetUsdRate();
decimal? eur = Bcv.GetRate("eur");
string? fecha = Bcv.GetValueDate();
BcvSnapshot actualizado = Bcv.Refresh();
```

## Firmas exactas

```csharp
public static class Bcv
{
    public static BcvSnapshot? GetSnapshot(string? cacheFile = null);
    public static decimal? GetRate(string code, string? cacheFile = null);
    public static decimal? GetUsdRate(string? cacheFile = null);
    public static string? GetValueDate(string? cacheFile = null);
    public static BcvSnapshot Refresh(string? cacheFile = null);
}
```

`BcvSnapshot` tiene propiedades `init` con `[JsonPropertyName]`: `SchemaVersion` (int), `Source`, `FetchedAt`, `ValueDate`, `Currency`, `Unit` y `Rates` (`Dictionary<string, decimal>`). La deserialización usa `PropertyNameCaseInsensitive = true`.

## Flujo del código

- `Resolve(cacheFile)` respeta el argumento, luego `BCV_CACHE_FILE`, luego `BCV_CACHE_DIR` (o `%USERPROFILE%/.bcv-scraper/cache`) y devuelve el último `bcv-*.json` por nombre.
- `Validate(snapshot)` exige `SchemaVersion == 1`, la URL exacta, 5 tasas y valores > 0; fallos -> `InvalidDataException`.
- `FindCore()` recorre 10 niveles desde `AppContext.BaseDirectory` buscando `core/bcv_core.py`, salvo que esté `BCV_CORE`.
- `Refresh()`: con `BCV_FETCH_COMMAND` usa `Process.Start` con `UseShellExecute = true`; si no, ejecuta `<BCV_PYTHON|python> <core> refresh` con salidas redirigidas y lanza `InvalidOperationException` con stderr o stdout si el exit code != 0. Al terminar llama a `GetSnapshot(cacheFile)`; si no hay snapshot, `FileNotFoundException`.

## Instalación

```bash
dotnet add MiApp.csproj reference lib/csharp/BcvScraper/BcvScraper.csproj
```

## Notas

- Se usa `decimal` para no perder precisión en tasas con muchas cifras.
- `GetRate` convierte el código con `ToUpperInvariant()`; códigos desconocidos -> `null`.
- `Refresh(cacheFile)` acepta la ruta solo para la lectura final; el descargador escribe en su propia ruta (o `BCV_CACHE_FILE`).
