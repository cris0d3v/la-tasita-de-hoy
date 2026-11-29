package dev.bcv.scraper;

import java.math.BigDecimal;
import java.util.Map;

public record BcvSnapshot(
        int schemaVersion,
        String source,
        String fetchedAt,
        String valueDate,
        String currency,
        String unit,
        Map<String, BigDecimal> rates) {
}
