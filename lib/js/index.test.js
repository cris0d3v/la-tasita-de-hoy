import assert from 'node:assert/strict';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

import { cachePath, getRate, getSnapshot, getUsdRate, getValueDate, refresh } from './index.js';

const fixture = resolve(dirname(fileURLToPath(import.meta.url)), '..', '..', 'data', 'example-snapshot.json');

test('lee el snapshot y las funciones basicas', () => {
  assert.equal(getSnapshot(fixture).valueDate, '2026-11-30');
  assert.equal(getRate('usd', fixture), 928.5454);
  assert.equal(getUsdRate(fixture), 928.5454);
  assert.equal(getValueDate(fixture), '2026-11-30');
  assert.equal(getRate('XXX', fixture), null);
});

test('cachePath respeta BCV_CACHE_FILE', () => {
  const old = process.env.BCV_CACHE_FILE;
  process.env.BCV_CACHE_FILE = fixture;
  try {
    assert.equal(cachePath(), fixture);
  } finally {
    if (old === undefined) delete process.env.BCV_CACHE_FILE;
    else process.env.BCV_CACHE_FILE = old;
  }
});

test('refresh delega en el descargador y no hace HTTP desde el cliente', () => {
  const oldCommand = process.env.BCV_FETCH_COMMAND;
  const oldCache = process.env.BCV_CACHE_FILE;
  process.env.BCV_FETCH_COMMAND = 'node --version';
  process.env.BCV_CACHE_FILE = fixture;
  try {
    assert.equal(refresh().rates.USD, 928.5454);
  } finally {
    if (oldCommand === undefined) delete process.env.BCV_FETCH_COMMAND;
    else process.env.BCV_FETCH_COMMAND = oldCommand;
    if (oldCache === undefined) delete process.env.BCV_CACHE_FILE;
    else process.env.BCV_CACHE_FILE = oldCache;
  }
});
