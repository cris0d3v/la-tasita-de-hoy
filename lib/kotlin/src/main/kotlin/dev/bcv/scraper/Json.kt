package dev.bcv.scraper

import java.math.BigDecimal

internal object Json {
    fun parse(text: String): Any? = Parser(text).parse()

    private class Parser(private val text: String) {
        private var position = 0

        fun parse(): Any? {
            val result = value()
            space()
            require(done()) { "JSON invalido en el caracter $position" }
            return result
        }

        private fun done() = position >= text.length

        private fun space() {
            while (!done() && text[position].isWhitespace()) position += 1
        }

        private fun peek(): Char {
            space()
            require(!done()) { "JSON incompleto" }
            return text[position]
        }

        private fun value(): Any? = when (peek()) {
            '{' -> obj()
            '[' -> array()
            '"' -> string()
            't' -> literal("true", true)
            'f' -> literal("false", false)
            'n' -> literal("null", null)
            else -> number()
        }

        private fun literal(word: String, result: Any?): Any? {
            require(text.startsWith(word, position)) { "literal invalido en $position" }
            position += word.length
            return result
        }

        private fun obj(): Map<String, Any?> {
            position += 1
            val result = linkedMapOf<String, Any?>()
            if (peek() == '}') {
                position += 1
                return result
            }
            while (true) {
                require(peek() == '"') { "clave esperada en $position" }
                val key = string()
                require(peek() == ':') { "':' esperado en $position" }
                position += 1
                result[key] = value()
                val separator = peek()
                position += 1
                if (separator == '}') return result
                require(separator == ',') { "',' o '}' esperado en $position" }
            }
        }

        private fun array(): List<Any?> {
            position += 1
            val result = mutableListOf<Any?>()
            if (peek() == ']') {
                position += 1
                return result
            }
            while (true) {
                result.add(value())
                val separator = peek()
                position += 1
                if (separator == ']') return result
                require(separator == ',') { "',' o ']' esperado en $position" }
            }
        }

        private fun string(): String {
            position += 1
            val result = StringBuilder()
            while (!done()) {
                val current = text[position]
                position += 1
                if (current == '"') return result.toString()
                if (current != '\\') {
                    result.append(current)
                    continue
                }
                when (val escaped = text[position++]) {
                    '"', '\\', '/' -> result.append(escaped)
                    'b' -> result.append('\b')
                    'n' -> result.append('\n')
                    'r' -> result.append('\r')
                    't' -> result.append('\t')
                    'u' -> {
                        result.append(text.substring(position, position + 4).toInt(16).toChar())
                        position += 4
                    }
                    else -> throw IllegalArgumentException("escape invalido: $escaped")
                }
            }
            throw IllegalArgumentException("cadena sin cerrar")
        }

        private fun number(): BigDecimal {
            val start = position
            while (!done() && text[position] in "-+.eE0123456789") position += 1
            require(start != position) { "numero esperado en $position" }
            return text.substring(start, position).toBigDecimal()
        }
    }
}
