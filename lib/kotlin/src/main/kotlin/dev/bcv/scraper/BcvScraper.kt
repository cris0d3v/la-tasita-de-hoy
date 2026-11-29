package dev.bcv.scraper

import java.io.File
import java.math.BigDecimal

// ! El cliente solo lee la cache; refresh() delega en el descargador unico.

data class BcvSnapshot(
    val schemaVersion: Int,
    val source: String,
    val fetchedAt: String,
    val valueDate: String,
    val currency: String,
    val unit: String,
    val rates: Map<String, BigDecimal>,
)

object BcvScraper {
    private const val sourceUrl = "https://www.bcv.org.ve/"
    private val codes = listOf("USD", "EUR", "CNY", "TRY", "RUB")

    fun getSnapshot(file: File? = null): BcvSnapshot? {
        val path = cacheFile(file) ?: return null
        return convert(Json.parse(path.readText()))
    }

    fun getRate(code: String, file: File? = null): BigDecimal? =
        getSnapshot(file)?.rates?.get(code.uppercase())

    fun getUsdRate(file: File? = null): BigDecimal? = getRate("USD", file)

    fun getValueDate(file: File? = null): String? = getSnapshot(file)?.valueDate

    fun refresh(file: File? = null): BcvSnapshot {
        val command = System.getenv("BCV_FETCH_COMMAND")
        val process = if (!command.isNullOrBlank()) {
            ProcessBuilder(command.split(Regex("\\s+"))).inheritIO().start()
        } else {
            val python = System.getenv("BCV_PYTHON")
                ?: if (System.getProperty("os.name", "").lowercase().contains("win")) "python" else "python3"
            val core = System.getenv("BCV_CORE") ?: findCore()
            ProcessBuilder(python, core, "refresh").inheritIO().start()
        }
        if (process.waitFor() != 0) error("fallo el descargador")
        return getSnapshot(file) ?: error("no hay snapshot tras refresh")
    }

    private fun parents(): Sequence<File> = generateSequence(File(".").absoluteFile) { it.parentFile }

    // ? BCV_CORE permite usar la libreria sin el repo completo.
    private fun findCore(): String = parents()
        .map { File(it, "core/bcv_core.py") }
        .firstOrNull { it.exists() }?.path
        ?: error("no se encontro core/bcv_core.py; define BCV_CORE")

    private fun cacheFile(explicit: File?): File? {
        if (explicit != null) return explicit
        System.getenv("BCV_CACHE_FILE")?.takeIf { it.isNotBlank() }?.let { return File(it) }
        val folder = System.getenv("BCV_CACHE_DIR")
        val dir = if (folder.isNullOrBlank()) File(System.getProperty("user.home"), ".bcv-scraper/cache") else File(folder)
        if (!dir.isDirectory) return null
        return dir.listFiles { file -> file.name.matches(Regex("bcv-\\d{4}-\\d{2}-\\d{2}\\.json")) }
            ?.sortedByDescending { it.name }?.firstOrNull()
    }

    private fun convert(value: Any?): BcvSnapshot {
        require(value is Map<*, *>) { "snapshot invalido" }
        val version = value["schemaVersion"] as? Number ?: error("schemaVersion invalido")
        require(version.toInt() == 1 && value["source"] == sourceUrl) { "snapshot invalido" }
        val sourceRates = value["rates"] as? Map<*, *> ?: error("tasas invalidas")
        val rates = sourceRates.entries.associate { (key, rate) ->
            require(rate is BigDecimal && rate.signum() > 0) { "tasa invalida: $key" }
            key.toString() to rate
        }
        require(rates.size == 5 && codes.all { it in rates }) { "faltan divisas" }
        return BcvSnapshot(
            schemaVersion = 1,
            source = sourceUrl,
            fetchedAt = text(value, "fetchedAt"),
            valueDate = text(value, "valueDate"),
            currency = text(value, "currency"),
            unit = text(value, "unit"),
            rates = rates,
        )
    }

    private fun text(values: Map<*, *>, key: String): String =
        values[key] as? String ?: error("campo invalido: $key")
}
