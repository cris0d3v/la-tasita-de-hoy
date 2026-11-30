# Instalar las funciones Bash

No hay paquete publicado: el instalador copia los scripts a `~/.local/bin` (o a la ruta que pases).

```bash
bash ../la-tasita-de-hoy/lib/bash/install.sh
bash ../la-tasita-de-hoy/lib/bash/install.sh "$HOME/mis-scripts"
```

Uso:

```bash
source ~/.local/bin/bcv-scraper.sh
bcv_usd_rate
bcv_refresh
```

En Windows, `refresh.cmd` se copia junto al script. Define `BCV_CORE` si el repo no está junto a los scripts y quieres `bcv_refresh`.
