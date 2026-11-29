import { execFileSync, execSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

// ! Este cliente nunca hace HTTP: refresh() delega en core/bcv_core.py.

const CODES = ['USD', 'EUR', 'CNY', 'TRY', 'RUB'];
const dir = () => resolve(process.env.BCV_CACHE_DIR || join(homedir(), '.bcv-scraper', 'cache'));

export function cachePath() {
  if (process.env.BCV_CACHE_FILE) return resolve(process.env.BCV_CACHE_FILE);
  if (!existsSync(dir())) return null;
  const files = readdirSync(dir())
    .filter((name) => /^bcv-\d{4}-\d{2}-\d{2}\.json$/.test(name))
    .sort()
    .reverse();
  return files[0] ? join(dir(), files[0]) : null;
}

function check(snapshot) {
  if (!snapshot || snapshot.schemaVersion !== 1 || snapshot.source !== 'https://www.bcv.org.ve/') {
    throw new Error('snapshot invalido');
  }
  if (!snapshot.rates || CODES.some((code) => !(snapshot.rates[code] > 0))) {
    throw new Error('tasas invalidas');
  }
  return snapshot;
}

export function getSnapshot(file) {
  const path = file ? resolve(file) : cachePath();
  return path && existsSync(path) ? check(JSON.parse(readFileSync(path, 'utf8'))) : null;
}

export function getRate(code, file) {
  const snapshot = getSnapshot(file);
  return snapshot ? snapshot.rates[String(code).toUpperCase()] ?? null : null;
}

export function getUsdRate(file) {
  return getRate('USD', file);
}

export function getValueDate(file) {
  const snapshot = getSnapshot(file);
  return snapshot ? snapshot.valueDate : null;
}

function corePath() {
  // ? BCV_CORE permite instalar el cliente sin el repo; BCV_FETCH_COMMAND lo sustituye.
  if (process.env.BCV_CORE) return resolve(process.env.BCV_CORE);
  let folder = dirname(fileURLToPath(import.meta.url));
  for (let i = 0; i < 6; i += 1) {
    const candidate = join(folder, 'core', 'bcv_core.py');
    if (existsSync(candidate)) return candidate;
    folder = dirname(folder);
  }
  throw new Error('no se encontro core/bcv_core.py; define BCV_CORE o BCV_FETCH_COMMAND');
}

export function refresh() {
  if (process.env.BCV_FETCH_COMMAND) {
    execSync(process.env.BCV_FETCH_COMMAND, { stdio: 'pipe' });
  } else {
    const python = process.env.BCV_PYTHON || (process.platform === 'win32' ? 'python' : 'python3');
    execFileSync(python, [corePath(), 'refresh'], { stdio: 'pipe' });
  }
  return getSnapshot();
}
