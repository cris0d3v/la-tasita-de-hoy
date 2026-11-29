package bcv

import (
	"encoding/json"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"sort"
	"strings"
)

// ! El cliente nunca consulta al BCV: solo lee cache; Refresh delega en core.

const sourceURL = "https://www.bcv.org.ve/"

var codes = [5]string{"USD", "EUR", "CNY", "TRY", "RUB"}

type Snapshot struct {
	SchemaVersion int                `json:"schemaVersion"`
	Source        string             `json:"source"`
	FetchedAt     string             `json:"fetchedAt"`
	ValueDate     string             `json:"valueDate"`
	Currency      string             `json:"currency"`
	Unit          string             `json:"unit"`
	Rates         map[string]float64 `json:"rates"`
}

func cachePath(explicit string) string {
	if explicit != "" {
		return explicit
	}
	if file := os.Getenv("BCV_CACHE_FILE"); file != "" {
		return file
	}
	dir := os.Getenv("BCV_CACHE_DIR")
	if dir == "" {
		home, err := os.UserHomeDir()
		if err != nil {
			return ""
		}
		dir = filepath.Join(home, ".bcv-scraper", "cache")
	}
	entries, err := os.ReadDir(dir)
	if err != nil {
		return ""
	}
	var names []string
	for _, entry := range entries {
		name := entry.Name()
		if !entry.IsDir() && strings.HasPrefix(name, "bcv-") && strings.HasSuffix(name, ".json") {
			names = append(names, name)
		}
	}
	if len(names) == 0 {
		return ""
	}
	sort.Sort(sort.Reverse(sort.StringSlice(names)))
	return filepath.Join(dir, names[0])
}

func check(snapshot *Snapshot) error {
	if snapshot.SchemaVersion != 1 || snapshot.Source != sourceURL {
		return errors.New("snapshot invalido")
	}
	if len(snapshot.Rates) != 5 {
		return errors.New("tasas invalidas")
	}
	for _, code := range codes {
		if snapshot.Rates[code] <= 0 {
			return errors.New("tasas invalidas")
		}
	}
	return nil
}

func GetSnapshot(file string) (*Snapshot, error) {
	path := cachePath(file)
	if path == "" {
		return nil, nil
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var snapshot Snapshot
	if err := json.Unmarshal(data, &snapshot); err != nil {
		return nil, err
	}
	if err := check(&snapshot); err != nil {
		return nil, err
	}
	return &snapshot, nil
}

func GetRate(code, file string) (float64, error) {
	snapshot, err := GetSnapshot(file)
	if err != nil || snapshot == nil {
		return 0, err
	}
	return snapshot.Rates[strings.ToUpper(code)], nil
}

func GetUsdRate(file string) (float64, error) {
	return GetRate("USD", file)
}

func GetValueDate(file string) (string, error) {
	snapshot, err := GetSnapshot(file)
	if err != nil || snapshot == nil {
		return "", err
	}
	return snapshot.ValueDate, nil
}

func findCore() (string, error) {
	dir, err := os.Getwd()
	if err != nil {
		return "", err
	}
	for i := 0; i < 10; i++ {
		candidate := filepath.Join(dir, "core", "bcv_core.py")
		if _, err := os.Stat(candidate); err == nil {
			return candidate, nil
		}
		parent := filepath.Dir(dir)
		if parent == dir {
			break
		}
		dir = parent
	}
	return "", errors.New("no se encontro core/bcv_core.py; define BCV_CORE")
}

func Refresh(file string) (*Snapshot, error) {
	var cmd *exec.Cmd
	if configured := strings.TrimSpace(os.Getenv("BCV_FETCH_COMMAND")); configured != "" {
		cmd = exec.Command(configured)
	} else {
		python := os.Getenv("BCV_PYTHON")
		if python == "" {
			if runtime.GOOS == "windows" {
				python = "python"
			} else {
				python = "python3"
			}
		}
		core := os.Getenv("BCV_CORE")
		if core == "" {
			found, err := findCore()
			if err != nil {
				return nil, err
			}
			core = found
		}
		cmd = exec.Command(python, core, "refresh")
	}
	if err := cmd.Run(); err != nil {
		return nil, err
	}
	snapshot, err := GetSnapshot(file)
	if err != nil {
		return nil, err
	}
	if snapshot == nil {
		return nil, errors.New("no hay snapshot tras refresh")
	}
	return snapshot, nil
}
