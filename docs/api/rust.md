# API Rust

Archivo: [`lib/rust/src/lib.rs`](../../lib/rust/src/lib.rs). Crate `la-tasita-de-hoy` 1.0.0, edición 2021. Dependencias: `serde` (derive) y `serde_json`. **No verificada localmente**: no hay `cargo` en el entorno de desarrollo; ver [pruebas](../pruebas.md).

```rust
use bcv_scraper::{get_snapshot, get_rate, get_usd_rate, get_value_date, refresh};
use std::path::Path;

let snapshot = get_snapshot(None)?;             // Option<BcvSnapshot>
let usd = get_usd_rate(None)?;                  // Option<f64>
let eur = get_rate("eur", None)?;               // Option<f64>
let fecha = get_value_date(None)?;              // Option<String>
let actualizado = refresh(None)?;               // BcvSnapshot
```

## Firmas exactas

```rust
pub struct BcvSnapshot {
    pub schema_version: i32,
    pub source: String,
    pub fetched_at: String,
    pub value_date: String,
    pub currency: String,
    pub unit: String,
    pub rates: std::collections::HashMap<String, f64>,
}

pub fn cache_path(explicit: Option<&Path>) -> Option<PathBuf>;
pub fn get_snapshot(file: Option<&Path>) -> Result<Option<BcvSnapshot>, String>;
pub fn get_rate(code: &str, file: Option<&Path>) -> Result<Option<f64>, String>;
pub fn get_usd_rate(file: Option<&Path>) -> Result<Option<f64>, String>;
pub fn get_value_date(file: Option<&Path>) -> Result<Option<String>, String>;
pub fn refresh(file: Option<&Path>) -> Result<BcvSnapshot, String>;
```

`#[serde(rename_all = "camelCase")]` traduce los campos del JSON a los nombres snake_case del struct.

## Flujo del código

- `home()` usa `HOME` o `USERPROFILE`; `cache_path()` respeta el argumento, `BCV_CACHE_FILE`, `BCV_CACHE_DIR` o `~/.bcv-scraper/cache`, filtra archivos `bcv-*.json` y toma el máximo por `PathBuf::max`.
- `check()` valida `schema_version == 1`, la URL exacta, 5 claves y valores > 0; errores como `Err(String)`.
- `get_rate` usa `code.to_uppercase()` y `.copied()` sobre el `HashMap`.
- `find_core()` recorre los `ancestors()` de `current_dir()` buscando `core/bcv_core.py`, salvo `BCV_CORE`.
- `refresh(file)`: con `BCV_FETCH_COMMAND` llama a `Command::new(configured.trim()).status()`; si no, `<BCV_PYTHON|python3> <core> refresh`. Si el status no es success -> `Err("fallo el descargador")`; luego `get_snapshot(file)` y `ok_or_else(|| "no hay snapshot tras refresh")`.

## Instalación

```bash
cargo add la-tasita-de-hoy --path ./lib/rust
```

## Notas

- Es la única API que usa `Result` + `Option`: ausencia y error son conceptos distintos.
- `get_rate("XXX")` devuelve `Ok(None)`, no error.
- El nombre del crate en `Cargo.toml` es `la-tasita-de-hoy`; en Rust el módulo se importa como `bcv_scraper` (guion bajo).
