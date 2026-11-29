package bcv

import (
	"path/filepath"
	"testing"
)

func TestLeeElSnapshot(t *testing.T) {
	fixture := filepath.Join("..", "..", "data", "example-snapshot.json")

	snapshot, err := GetSnapshot(fixture)
	if err != nil || snapshot == nil {
		t.Fatalf("GetSnapshot: %v", err)
	}
	if snapshot.ValueDate != "2026-11-30" {
		t.Fatalf("valueDate incorrecto: %s", snapshot.ValueDate)
	}
	usd, err := GetRate("usd", fixture)
	if err != nil || usd != 928.5454 {
		t.Fatalf("USD incorrecto: %v %v", usd, err)
	}
	date, err := GetValueDate(fixture)
	if err != nil || date != "2026-11-30" {
		t.Fatalf("GetValueDate incorrecto: %v %v", date, err)
	}
	unknown, err := GetRate("XXX", fixture)
	if err != nil || unknown != 0 {
		t.Fatalf("divisa desconocida debe ser 0: %v %v", unknown, err)
	}
}
