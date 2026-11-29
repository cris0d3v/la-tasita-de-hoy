using System.Text.Json.Serialization;

namespace BcvScraper;

public sealed class BcvSnapshot
{
    [JsonPropertyName("schemaVersion")]
    public int SchemaVersion { get; init; }

    [JsonPropertyName("source")]
    public string Source { get; init; } = "";

    [JsonPropertyName("fetchedAt")]
    public string FetchedAt { get; init; } = "";

    [JsonPropertyName("valueDate")]
    public string ValueDate { get; init; } = "";

    [JsonPropertyName("currency")]
    public string Currency { get; init; } = "";

    [JsonPropertyName("unit")]
    public string Unit { get; init; } = "";

    [JsonPropertyName("rates")]
    public Dictionary<string, decimal> Rates { get; init; } = new();
}
