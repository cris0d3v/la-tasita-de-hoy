using System.Diagnostics;
using System.Text.Json;

// ! El cliente solo lee la cache; Refresh() delega en el descargador unico.

namespace BcvScraper;

public static class Bcv
{
    private static readonly string[] Codes = ["USD", "EUR", "CNY", "TRY", "RUB"];

    private static readonly JsonSerializerOptions Json = new() { PropertyNameCaseInsensitive = true };

    public static BcvSnapshot? GetSnapshot(string? cacheFile = null)
    {
        var path = Resolve(cacheFile);
        if (path is null) return null;
        var snapshot = JsonSerializer.Deserialize<BcvSnapshot>(File.ReadAllText(path), Json);
        Validate(snapshot);
        return snapshot;
    }

    public static decimal? GetRate(string code, string? cacheFile = null)
    {
        var rates = GetSnapshot(cacheFile)?.Rates;
        return rates is not null && rates.TryGetValue(code.ToUpperInvariant(), out var value) ? value : null;
    }

    public static decimal? GetUsdRate(string? cacheFile = null) => GetRate("USD", cacheFile);

    public static string? GetValueDate(string? cacheFile = null) => GetSnapshot(cacheFile)?.ValueDate;

    public static BcvSnapshot Refresh(string? cacheFile = null)
    {
        var command = Environment.GetEnvironmentVariable("BCV_FETCH_COMMAND");
        if (!string.IsNullOrWhiteSpace(command))
        {
            using var process = Process.Start(new ProcessStartInfo(command) { UseShellExecute = true })
                ?? throw new InvalidOperationException("no se pudo iniciar el descargador");
            process.WaitForExit();
            if (process.ExitCode != 0) throw new InvalidOperationException($"exit {process.ExitCode}");
        }
        else
        {
            var python = Environment.GetEnvironmentVariable("BCV_PYTHON")
                ?? (OperatingSystem.IsWindows() ? "python" : "python3");
            Run(python, Environment.GetEnvironmentVariable("BCV_CORE") ?? FindCore(), "refresh");
        }

        return GetSnapshot(cacheFile) ?? throw new FileNotFoundException("no hay snapshot tras refresh");
    }

    private static void Run(string file, params string[] args)
    {
        var start = new ProcessStartInfo(file)
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        foreach (var arg in args) start.ArgumentList.Add(arg);
        using var process = Process.Start(start) ?? throw new InvalidOperationException("no se pudo iniciar el descargador");
        var output = process.StandardOutput.ReadToEnd();
        var error = process.StandardError.ReadToEnd();
        process.WaitForExit();
        if (process.ExitCode != 0)
            throw new InvalidOperationException(string.IsNullOrWhiteSpace(error) ? output.Trim() : error.Trim());
    }

    private static string? Resolve(string? cacheFile)
    {
        if (!string.IsNullOrWhiteSpace(cacheFile)) return Path.GetFullPath(cacheFile);
        var configured = Environment.GetEnvironmentVariable("BCV_CACHE_FILE");
        if (!string.IsNullOrWhiteSpace(configured)) return Path.GetFullPath(configured);

        var folder = Environment.GetEnvironmentVariable("BCV_CACHE_DIR");
        var dir = string.IsNullOrWhiteSpace(folder)
            ? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".bcv-scraper", "cache")
            : Path.GetFullPath(folder);
        return Directory.Exists(dir)
            ? Directory.GetFiles(dir, "bcv-*.json").OrderByDescending(name => name).FirstOrDefault()
            : null;
    }

    // ? BCV_CORE permite usar el paquete sin clonar el repo completo.
    private static string FindCore()
    {
        var dir = AppContext.BaseDirectory;
        for (var i = 0; i < 10; i += 1)
        {
            var candidate = Path.Combine(dir, "core", "bcv_core.py");
            if (File.Exists(candidate)) return candidate;
            dir = Directory.GetParent(dir)?.FullName ?? dir;
        }
        throw new FileNotFoundException("no se encontro core/bcv_core.py; define BCV_CORE");
    }

    private static void Validate(BcvSnapshot? snapshot)
    {
        if (snapshot is null || snapshot.SchemaVersion != 1 || snapshot.Source != "https://www.bcv.org.ve/")
            throw new InvalidDataException("snapshot invalido");
        if (snapshot.Rates.Count != 5 || Codes.Any(code => !snapshot.Rates.TryGetValue(code, out var value) || value <= 0))
            throw new InvalidDataException("tasas invalidas");
    }
}
