"""Pruebas sin red: usan la fixture de la portada del BCV."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "core"))
sys.path.insert(0, str(ROOT / "lib" / "python"))

import bcv_core  # noqa: E402
import bcv_scraper  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "bcv_home_2026-11-30.html"
HTML = FIXTURE.read_bytes()
NOW = datetime(2026, 11, 29, 10, 15, tzinfo=bcv_core.CARACAS)


def ok_get(url, headers):  # noqa: ANN001
    return 200, {"ETag": "fixture-etag"}, HTML


class ParseTests(unittest.TestCase):
    def test_fixture_extrae_las_cinco_divisas_y_la_fecha(self) -> None:
        snapshot = bcv_core.parse_snapshot(HTML, fetched_at=NOW, now=NOW)
        self.assertEqual(snapshot["valueDate"], "2026-11-30")
        self.assertEqual(snapshot["rates"]["USD"], 928.5454)
        self.assertEqual(snapshot["rates"]["EUR"], 1016.30222575)
        self.assertEqual(snapshot["rates"]["CNY"], 139.55743593)
        self.assertEqual(snapshot["rates"]["TRY"], 18.28489566)
        self.assertEqual(snapshot["rates"]["RUB"], 11.31337678)

    def test_ignora_el_bloque_obsoleto_de_2019(self) -> None:
        snapshot = bcv_core.parse_snapshot(HTML, now=NOW)
        self.assertEqual(snapshot["rates"]["USD"], 928.5454)
        self.assertNotIn(5355.5058, snapshot["rates"].values())

    def test_falta_una_divisa(self) -> None:
        roto = HTML.replace(b"USD 928,54540000", b"")
        with self.assertRaises(bcv_core.ParseError):
            bcv_core.parse_snapshot(roto, now=NOW)

    def test_fecha_fuera_de_ventana(self) -> None:
        viejo = HTML.replace(b"30 Noviembre  2026", b"30 Noviembre  2019")
        with self.assertRaises(bcv_core.ParseError):
            bcv_core.parse_snapshot(viejo, now=NOW)


class CacheTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.cache = self.root / "cache" / "bcv-2026-11-29.json"
        self.state = self.root / "state.json"
        self.lock = self.root / ".lock"
        self.env = {
            "BCV_CACHE_FILE": str(self.cache),
            "BCV_STATE_FILE": str(self.state),
            "BCV_LOCK_FILE": str(self.lock),
        }
        self.old = {key: os.environ.get(key) for key in self.env}
        for key, value in self.env.items():
            os.environ[key] = value

    def tearDown(self) -> None:
        for key, value in self.old.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        self.tmp.cleanup()

    def refresh(self, getter, **kwargs):  # noqa: ANN001, ANN002
        return bcv_core.refresh(
            http_get=getter,
            now=NOW,
            cache_file_path=self.cache,
            state_path=self.state,
            lock_path=self.lock,
            sleep=lambda _: None,
            **kwargs,
        )

    def test_descarga_y_reutiliza_la_cache_el_mismo_dia(self) -> None:
        first = self.refresh(ok_get)
        self.assertEqual(first["rates"]["USD"], 928.5454)

        def sin_red(url, headers):  # noqa: ANN001
            self.fail("no debio consultar la red el segundo dia")

        second = self.refresh(sin_red)
        self.assertEqual(second, first)
        self.assertEqual(json.loads(self.state.read_text())["lastAttemptDay"], "2026-11-29")

    def test_fallo_no_tiene_reintento_el_mismo_dia(self) -> None:
        def falla(url, headers):  # noqa: ANN001
            return 503, {}, b""

        with self.assertRaises(bcv_core.UpstreamError):
            self.refresh(falla)
        self.assertIn("HTTP 503", json.loads(self.state.read_text())["lastError"])

        def sin_red(url, headers):  # noqa: ANN001
            self.fail("no debio reintentar despues de un fallo")

        with self.assertRaises(bcv_core.FetchDisabled):
            self.refresh(sin_red)

    def test_lock_activo_bloquea_la_descarga(self) -> None:
        self.lock.write_text("otro-proceso")
        with self.assertRaises(bcv_core.LockBusy):
            self.refresh(lambda u, h: self.fail("no debio consultar la red"))

    def test_user_agent_es_identificable_y_configurable(self) -> None:
        self.assertIn("la-tasita-de-hoy/1.0", bcv_core.user_agent())
        os.environ["BCV_CONTACT"] = "prueba@example.com"
        try:
            self.assertIn("prueba@example.com", bcv_core.user_agent())
        finally:
            del os.environ["BCV_CONTACT"]


class ClientTests(unittest.TestCase):
    def test_cliente_python_lee_snapshot(self) -> None:
        snapshot = bcv_scraper.get_snapshot(ROOT / "data" / "example-snapshot.json")
        self.assertIsNotNone(snapshot)
        self.assertEqual(bcv_scraper.get_rate("usd", ROOT / "data" / "example-snapshot.json"), 928.5454)
        self.assertEqual(
            bcv_scraper.get_usd_rate(ROOT / "data" / "example-snapshot.json"), 928.5454
        )
        self.assertEqual(
            bcv_scraper.get_value_date(ROOT / "data" / "example-snapshot.json"), "2026-11-30"
        )
        self.assertIsNone(bcv_scraper.get_rate("XXX", ROOT / "data" / "example-snapshot.json"))

    def test_instalacion_aislada_como_paquete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / "bcv"
            package.mkdir()
            for name in ("bcv_core.py", "bcv_scraper.py"):
                shutil.copy(ROOT / ("core" if name == "bcv_core.py" else "lib/python") / name, package / name)
            (package / "__init__.py").write_text(
                "from .bcv_scraper import get_rate, get_snapshot, get_usd_rate, get_value_date, refresh\n",
                encoding="utf-8",
            )
            env = {**os.environ, "PYTHONPATH": tmp}
            script = "from bcv import get_usd_rate; print(get_usd_rate(%r))" % str(
                ROOT / "data" / "example-snapshot.json"
            )
            result = subprocess.run(
                [sys.executable, "-c", script],
                cwd=tmp,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.stdout.strip(), "928.5454", result.stderr)

    def test_instalacion_con_pip_en_venv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            venv = Path(tmp) / "venv"
            subprocess.run(
                [sys.executable, "-m", "venv", str(venv)],
                capture_output=True,
                text=True,
                check=True,
            )
            python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            install = subprocess.run(
                [str(python), "-m", "pip", "install", "--no-deps", str(ROOT / "lib" / "python")],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(install.returncode, 0, install.stderr)
            script = "from bcv_scraper import get_usd_rate; print(get_usd_rate(%r))" % str(
                ROOT / "data" / "example-snapshot.json"
            )
            result = subprocess.run(
                [str(python), "-c", script],
                cwd=tmp,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.stdout.strip(), "928.5454", result.stderr)


if __name__ == "__main__":
    unittest.main()
