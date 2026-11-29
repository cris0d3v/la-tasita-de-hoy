# Cliente Rust

Usa `serde_json`. `refresh()` delega en el descargador único; el resto solo lee la caché.

```rust
let snapshot = bcv_scraper::get_snapshot(None)?;
let usd = bcv_scraper::get_usd_rate(None)?;
bcv_scraper::refresh(None)?;
```

```bash
cargo test
```

Nota: en el entorno donde se generó el repo no estaba instalado `cargo`, así que este cliente no se pudo compilar allí.
