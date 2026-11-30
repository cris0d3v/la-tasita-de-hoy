# Instalar y empaquetar el cliente C#

El paquete `la-tasita-de-hoy` es independiente: no incluye ni referencia otras carpetas del repositorio.

## Desde el proyecto local

```bash
dotnet add MiApp.csproj reference ../la-tasita-de-hoy/lib/csharp/BcvScraper/BcvScraper.csproj
```

## Generar el paquete NuGet local

Desde la raíz del repo:

```bash
dotnet pack lib/csharp/BcvScraper/BcvScraper.csproj -c Release --output ./nupkgs
```

Debe aparecer `./nupkgs/la-tasita-de-hoy.1.0.0.nupkg`. El `README.md` del paquete se toma solo de `lib/csharp/BcvScraper/README.md`.

## Probar la instalación local en otro proyecto

Desde la raíz del repo:

```bash
dotnet new console -o demo-csharp
dotnet add demo-csharp/demo-csharp.csproj package la-tasita-de-hoy --version 1.0.0 --source ./nupkgs
dotnet run --project demo-csharp
```

Dentro de `demo-csharp/Program.cs`:

```csharp
using BcvScraper;

Console.WriteLine(Bcv.GetUsdRate());
```

Leer no requiere Python. Para `Refresh()`, define `BCV_CORE` o `BCV_FETCH_COMMAND`; el paquete no contiene el descargador.

## Publicar en NuGet.org

```powershell
$env:NUGET_API_KEY = "tu-api-key"
dotnet nuget push ./nupkgs/la-tasita-de-hoy.1.0.0.nupkg --api-key $env:NUGET_API_KEY --source https://api.nuget.org/v3/index.json
```

La licencia declarada es MIT y el repositorio está en `https://github.com/cris0d3v/la-tasita-de-hoy`.
