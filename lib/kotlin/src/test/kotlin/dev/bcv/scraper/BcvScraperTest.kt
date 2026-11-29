package dev.bcv.scraper

import java.io.File
import java.math.BigDecimal

fun main() {
    val fixture = generateSequence(File(".").absoluteFile) { it.parentFile }
        .map { File(it, "data/example-snapshot.json") }
        .first { it.exists() }

    val snapshot = BcvScraper.getSnapshot(fixture) ?: error("getSnapshot devolvio null")
    check(snapshot.valueDate == "2026-11-30") { "valueDate incorrecto" }
    check(BcvScraper.getRate("usd", fixture) == BigDecimal("928.5454")) { "USD incorrecto" }
    check(BcvScraper.getUsdRate(fixture) == BcvScraper.getRate("USD", fixture)) { "getUsdRate incorrecto" }
    check(BcvScraper.getValueDate(fixture) == "2026-11-30") { "getValueDate incorrecto" }
    check(BcvScraper.getRate("XXX", fixture) == null) { "divisa desconocida debe ser null" }

    println("Kotlin OK")
}
