# Instalar el cliente Go

No hay módulo publicado: se apunta al repo local con `replace`.

```bash
cd mi-app
go mod edit -replace=la-tasita-de-hoy=../la-tasita-de-hoy/lib/go
go mod edit -require=la-tasita-de-hoy@v0.0.0
```

Sin dependencias externas (solo `encoding/json`). Verificación: `go test ./...` dentro de `lib/go`.

```go
import bcv "la-tasita-de-hoy"

usd, err := bcv.GetUsdRate("")
_, err = bcv.Refresh("")
```

Leer no requiere Python. Para `Refresh()`, define `BCV_CORE` si el repo no está junto al proyecto.
