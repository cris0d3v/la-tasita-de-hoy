package dev.bcv.scraper;

import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

final class Json {
    private Json() {
    }

    static Object parse(String text) {
        Parser parser = new Parser(text);
        Object value = parser.value();
        parser.space();
        if (!parser.done()) {
            throw new IllegalArgumentException("JSON invalido en el caracter " + parser.position);
        }
        return value;
    }

    private static final class Parser {
        private final String text;
        private int position;

        private Parser(String text) {
            this.text = text;
        }

        private boolean done() {
            return position >= text.length();
        }

        private void space() {
            while (!done() && Character.isWhitespace(text.charAt(position))) {
                position += 1;
            }
        }

        private char peek() {
            space();
            if (done()) {
                throw new IllegalArgumentException("JSON incompleto");
            }
            return text.charAt(position);
        }

        private Object value() {
            return switch (peek()) {
                case '{' -> object();
                case '[' -> array();
                case '"' -> string();
                case 't' -> literal("true", Boolean.TRUE);
                case 'f' -> literal("false", Boolean.FALSE);
                case 'n' -> literal("null", null);
                default -> number();
            };
        }

        private Object literal(String word, Object value) {
            if (!text.startsWith(word, position)) {
                throw new IllegalArgumentException("literal invalido en " + position);
            }
            position += word.length();
            return value;
        }

        private Map<String, Object> object() {
            position += 1;
            Map<String, Object> values = new LinkedHashMap<>();
            if (peek() == '}') {
                position += 1;
                return values;
            }
            while (true) {
                if (peek() != '"') {
                    throw new IllegalArgumentException("clave esperada en " + position);
                }
                String key = string();
                if (peek() != ':') {
                    throw new IllegalArgumentException("':' esperado en " + position);
                }
                position += 1;
                values.put(key, value());
                char separator = peek();
                position += 1;
                if (separator == '}') {
                    return values;
                }
                if (separator != ',') {
                    throw new IllegalArgumentException("',' o '}' esperado en " + position);
                }
            }
        }

        private List<Object> array() {
            position += 1;
            List<Object> values = new ArrayList<>();
            if (peek() == ']') {
                position += 1;
                return values;
            }
            while (true) {
                values.add(value());
                char separator = peek();
                position += 1;
                if (separator == ']') {
                    return values;
                }
                if (separator != ',') {
                    throw new IllegalArgumentException("',' o ']' esperado en " + position);
                }
            }
        }

        private String string() {
            position += 1;
            StringBuilder result = new StringBuilder();
            while (!done()) {
                char c = text.charAt(position);
                position += 1;
                if (c == '"') {
                    return result.toString();
                }
                if (c != '\\') {
                    result.append(c);
                    continue;
                }
                char escaped = text.charAt(position);
                position += 1;
                switch (escaped) {
                    case '"', '\\', '/' -> result.append(escaped);
                    case 'b' -> result.append('\b');
                    case 'f' -> result.append('\f');
                    case 'n' -> result.append('\n');
                    case 'r' -> result.append('\r');
                    case 't' -> result.append('\t');
                    case 'u' -> {
                        result.append((char) Integer.parseInt(text.substring(position, position + 4), 16));
                        position += 4;
                    }
                    default -> throw new IllegalArgumentException("escape invalido: " + escaped);
                }
            }
            throw new IllegalArgumentException("cadena sin cerrar");
        }

        private BigDecimal number() {
            int start = position;
            while (!done() && "-+.eE0123456789".indexOf(text.charAt(position)) >= 0) {
                position += 1;
            }
            if (start == position) {
                throw new IllegalArgumentException("numero esperado en " + position);
            }
            try {
                return new BigDecimal(text.substring(start, position));
            } catch (NumberFormatException exc) {
                throw new IllegalArgumentException("numero invalido en " + start, exc);
            }
        }
    }
}
