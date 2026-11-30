# Instalar el cliente Rust

No hay crate publicado en crates.io: se añade por ruta local con `cargo add`.

```bash
cd mi-app
cargo add la-tasita-de-hoy --path ../la-tasita-de-hoy/lib/rust
```

Esto añade `serde` y `serde_json` a tu `Cargo.lock`. Verificación: `cargo test` dentro de `lib/rust`.

```rust
let usd = bcv_scraper::get_usd_rate(None)?;
bcv_scraper::refresh(None)?;
```

Leer no requiere Python. Para `refresh()`, define `BCV_CORE` si el repo no está junto al proyecto.
