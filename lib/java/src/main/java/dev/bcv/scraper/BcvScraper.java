package dev.bcv.scraper;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Stream;

// ! El cliente solo lee la cache; refresh() delega en el descargador unico.

public final class BcvScraper {
    private static final String SOURCE = "https://www.bcv.org.ve/";
    private static final List<String> CODES = List.of("USD", "EUR", "CNY", "TRY", "RUB");

    private BcvScraper() {
    }

    public static BcvSnapshot getSnapshot() {
        return getSnapshot(null);
    }

    public static BcvSnapshot getSnapshot(Path file) {
        Path path = cacheFile(file);
        if (path == null) {
            return null;
        }
        try {
            return convert(Json.parse(Files.readString(path)));
        } catch (IOException exc) {
            throw new UncheckedIOException(exc);
        }
    }

    public static BigDecimal getRate(String code) {
        return getRate(code, null);
    }

    public static BigDecimal getRate(String code, Path file) {
        BcvSnapshot snapshot = getSnapshot(file);
        return snapshot == null ? null : snapshot.rates().get(code.toUpperCase());
    }

    public static BigDecimal getUsdRate(Path file) {
        return getRate("USD", file);
    }

    public static String getValueDate(Path file) {
        BcvSnapshot snapshot = getSnapshot(file);
        return snapshot == null ? null : snapshot.valueDate();
    }

    public static BcvSnapshot refresh() {
        String command = System.getenv("BCV_FETCH_COMMAND");
        try {
            if (command != null && !command.isBlank()) {
                if (new ProcessBuilder(command.split("\\s+")).inheritIO().start().waitFor() != 0) {
                    throw new IllegalStateException("fallo el descargador");
                }
            } else {
                String python = envOr("BCV_PYTHON", isWindows() ? "python" : "python3");
                String core = envOr("BCV_CORE", findCore());
                if (new ProcessBuilder(python, core, "refresh").inheritIO().start().waitFor() != 0) {
                    throw new IllegalStateException("fallo el descargador");
                }
            }
        } catch (IOException exc) {
            throw new UncheckedIOException(exc);
        } catch (InterruptedException exc) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(exc);
        }

        BcvSnapshot snapshot = getSnapshot();
        if (snapshot == null) {
            throw new IllegalStateException("no hay snapshot tras refresh");
        }
        return snapshot;
    }

    private static boolean isWindows() {
        return System.getProperty("os.name", "").toLowerCase().contains("win");
    }

    private static String envOr(String key, String fallback) {
        String value = System.getenv(key);
        return value == null || value.isBlank() ? fallback : value;
    }

    // ? BCV_CORE permite usar la libreria sin el repo completo.
    private static String findCore() {
        Path dir = Path.of(System.getProperty("user.dir")).toAbsolutePath();
        for (int i = 0; i < 10; i += 1) {
            Path candidate = dir.resolve("core").resolve("bcv_core.py");
            if (Files.exists(candidate)) {
                return candidate.toString();
            }
            dir = dir.getParent() == null ? dir : dir.getParent();
        }
        throw new IllegalStateException("no se encontro core/bcv_core.py; define BCV_CORE");
    }

    private static Path cacheFile(Path explicit) {
        if (explicit != null) {
            return explicit;
        }
        String configured = System.getenv("BCV_CACHE_FILE");
        if (configured != null && !configured.isBlank()) {
            return Path.of(configured);
        }
        String folder = System.getenv("BCV_CACHE_DIR");
        Path dir = folder == null || folder.isBlank()
                ? Path.of(System.getProperty("user.home"), ".bcv-scraper", "cache")
                : Path.of(folder);
        if (!Files.isDirectory(dir)) {
            return null;
        }
        try (Stream<Path> files = Files.list(dir)) {
            return files
                    .filter(path -> path.getFileName().toString().matches("bcv-\\d{4}-\\d{2}-\\d{2}\\.json"))
                    .sorted(Comparator.reverseOrder())
                    .findFirst()
                    .orElse(null);
        } catch (IOException exc) {
            throw new UncheckedIOException(exc);
        }
    }

    private static BcvSnapshot convert(Object value) {
        if (!(value instanceof Map<?, ?> raw)
                || !(raw.get("schemaVersion") instanceof Number version)
                || version.intValue() != 1
                || !SOURCE.equals(raw.get("source"))) {
            throw new IllegalArgumentException("snapshot invalido");
        }
        if (!(raw.get("rates") instanceof Map<?, ?> sourceRates)) {
            throw new IllegalArgumentException("tasas invalidas");
        }
        Map<String, BigDecimal> rates = new HashMap<>();
        for (Map.Entry<?, ?> entry : sourceRates.entrySet()) {
            if (!(entry.getValue() instanceof BigDecimal number) || number.signum() <= 0) {
                throw new IllegalArgumentException("tasa invalida: " + entry.getKey());
            }
            rates.put(String.valueOf(entry.getKey()), number);
        }
        if (rates.size() != 5 || CODES.stream().anyMatch(code -> !rates.containsKey(code))) {
            throw new IllegalArgumentException("faltan divisas");
        }
        return new BcvSnapshot(
                1,
                SOURCE,
                text(raw, "fetchedAt"),
                text(raw, "valueDate"),
                text(raw, "currency"),
                text(raw, "unit"),
                Map.copyOf(rates));
    }

    private static String text(Map<?, ?> values, String key) {
        Object value = values.get(key);
        if (!(value instanceof String text)) {
            throw new IllegalArgumentException("campo invalido: " + key);
        }
        return text;
    }
}
