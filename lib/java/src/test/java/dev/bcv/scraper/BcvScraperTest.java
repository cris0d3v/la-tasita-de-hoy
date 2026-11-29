package dev.bcv.scraper;

import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;

public final class BcvScraperTest {
    private BcvScraperTest() {
    }

    public static void main(String[] args) throws Exception {
        Path dir = Path.of(".").toAbsolutePath();
        Path fixture = null;
        for (int i = 0; i < 10; i += 1) {
            Path candidate = dir.resolve("data").resolve("example-snapshot.json");
            if (Files.exists(candidate)) {
                fixture = candidate;
                break;
            }
            dir = dir.getParent() == null ? dir : dir.getParent();
        }
        if (fixture == null) {
            throw new IllegalStateException("no se encontro data/example-snapshot.json");
        }

        BcvSnapshot snapshot = BcvScraper.getSnapshot(fixture);
        check(snapshot != null, "getSnapshot devolvio null");
        check("2026-11-30".equals(snapshot.valueDate()), "valueDate incorrecto");
        check(new BigDecimal("928.5454").compareTo(BcvScraper.getRate("usd", fixture)) == 0, "USD incorrecto");
        check(BcvScraper.getUsdRate(fixture).compareTo(BcvScraper.getRate("USD", fixture)) == 0, "getUsdRate incorrecto");
        check("2026-11-30".equals(BcvScraper.getValueDate(fixture)), "getValueDate incorrecto");
        check(BcvScraper.getRate("XXX", fixture) == null, "divisa desconocida debe ser null");

        System.out.println("Java OK");
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new IllegalStateException(message);
        }
    }
}
