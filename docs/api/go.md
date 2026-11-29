# API Go

Archivo: [`lib/go/bcv.go`](../../lib/go/bcv.go). Módulo `la-tasita-de-hoy`, Go 1.21, sin dependencias externas (`encoding/json`). **No verificada localmente**: no hay `go` en el entorno de desarrollo; ver [pruebas](../pruebas.md).

```go
import bcv "la-tasita-de-hoy"

snapshot, err := bcv.GetSnapshot("")       // *Snapshot, error
usd, err := bcv.GetUsdRate("")             // float64, error
eur, err := bcv.GetRate("eur", "")         // float64, error
fecha, err := bcv.GetValueDate("")         // string, error
actualizado, err := bcv.Refresh("")        // *Snapshot, error
```

## Firmas exactas

```go
type Snapshot struct {
    SchemaVersion int                `json:"schemaVersion"`
    Source        string             `json:"source"`
    FetchedAt     string             `json:"fetchedAt"`
    ValueDate     string             `json:"valueDate"`
    Currency      string             `json:"currency"`
    Unit          string             `json:"unit"`
    Rates         map[string]float64 `json:"rates"`
}

func GetSnapshot(file string) (*Snapshot, error)
func GetRate(code, file string) (float64, error)
func GetUsdRate(file string) (float64, error)
func GetValueDate(file string) (string, error)
func Refresh(file string) (*Snapshot, error)
```

No se exporta `cachePath`: es privada.

## Flujo del código

- `cachePath(explicit)` usa el argumento, `BCV_CACHE_FILE`, `BCV_CACHE_DIR` o `~/.bcv-scraper/cache`; lista entradas que empiecen por `bcv-` y terminen en `.json`, las ordena al revés con `sort.Reverse(sort.StringSlice(names))` y devuelve la primera.
- `check(snapshot)` valida `SchemaVersion == 1`, la URL exacta, 5 tasas y valores > 0.
- `GetSnapshot` devuelve `nil, nil` si no hay ruta o archivo; errores de lectura/JSON/validación se propagan.
- `findCore()` recorre 10 niveles desde `os.Getwd()` buscando `core/bcv_core.py`, salvo `BCV_CORE`.
- `Refresh(file)`: usa `BCV_FETCH_COMMAND` si está definido (`exec.Command(configured)`); si no, `<BCV_PYTHON|python3> <core> refresh`. Con `cmd.Run()` comprueba el error; luego `GetSnapshot(file)` y error si es `nil`.

## Instalación

```bash
go mod edit -replace=la-tasita-de-hoy=./lib/go
go mod edit -require=la-tasita-de-hoy@v0.0.0
```

## Notas

- `GetRate` aplica `strings.ToUpper(code)`. Como `float64` no tiene `null`, una divisa desconocida o un snapshot ausente devuelve `0, nil`.
- `GetValueDate` sin snapshot devuelve `"", nil`.
- La diferencia de `nil` entre «no hay datos» y «error» es la principal particularidad frente al resto de APIs.
