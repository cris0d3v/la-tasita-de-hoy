using BcvScraper;

static void Check(bool condition, string message)
{
    if (!condition) throw new Exception(message);
}

static string Fixture()
{
    var dir = AppContext.BaseDirectory;
    for (var i = 0; i < 10; i += 1)
    {
        var candidate = Path.Combine(dir, "data", "example-snapshot.json");
        if (File.Exists(candidate)) return candidate;
        dir = Directory.GetParent(dir)?.FullName ?? dir;
    }
    throw new FileNotFoundException("no se encontro data/example-snapshot.json");
}

var file = Fixture();
var snapshot = Bcv.GetSnapshot(file);
Check(snapshot is not null, "GetSnapshot devolvio null");
Check(snapshot!.ValueDate == "2026-11-30", "valueDate incorrecto");
Check(Bcv.GetRate("usd", file) == 928.5454m, "USD incorrecto");
Check(Bcv.GetUsdRate(file) == Bcv.GetRate("USD", file), "GetUsdRate incorrecto");
Check(Bcv.GetValueDate(file) == "2026-11-30", "GetValueDate incorrecto");
Check(Bcv.GetRate("XXX", file) is null, "divisa desconocida debe ser null");

Console.WriteLine("C# OK");
