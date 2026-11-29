# Instalar y empaquetar el cliente Python

El paquete `bcv-scraper-client` es independiente: incluye solo `bcv_scraper.py` y su `README.md`.

## Desde el proyecto local

```bash
python -m pip install ./lib/python
```

## Generar el wheel local

Desde la raíz del repo:

```bash
python -m pip wheel ./lib/python --no-deps -w ./wheels
```

Debe aparecer `./wheels/bcv_scraper_client-0.1.0-py3-none-any.whl`.

## Probar la instalación local en otro entorno

```bash
python -m venv demo-python
./demo-python/Scripts/python -m pip install ./wheels/bcv_scraper_client-0.1.0-py3-none-any.whl
./demo-python/Scripts/python -c "from bcv_scraper import get_usd_rate; print(get_usd_rate())"
```

En Linux/macOS usa `./demo-python/bin/python`. Leer no requiere Python del repo ni dependencias; para `refresh()` define `BCV_CORE` o `BCV_FETCH_COMMAND`.

## Publicar en PyPI

```bash
python -m pip install --upgrade twine
python -m twine upload ./wheels/*
```

Twine pedirá las credenciales o leerá `TWINE_USERNAME` y `TWINE_PASSWORD`. Para TestPyPI añade `--repository-url https://test.pypi.org/legacy/`.
