# Cliente Go

Solo biblioteca estándar (`encoding/json`). `Refresh` delega en el descargador único.

```go
snapshot, err := bcv.GetSnapshot("")
usd, err := bcv.GetUsdRate("")
snapshot, err = bcv.Refresh("")
```

```bash
go test ./...
```

Nota: en el entorno donde se generó el repo no estaba instalado `go`, así que este cliente no se pudo compilar allí.
