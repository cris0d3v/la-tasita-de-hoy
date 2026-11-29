import {
  getRate,
  getSnapshot,
  getUsdRate,
  getValueDate,
  refresh,
  type BcvSnapshot,
  type CurrencyCode,
} from './index.js';

const code: CurrencyCode = 'USD';
const snapshot: BcvSnapshot | null = getSnapshot('data/example-snapshot.json');
const rate: number | null = getRate(code);
const usd: number | null = getUsdRate();
const date: string | null = getValueDate();
// ? Solo se comprueba la firma: ejecutar refresh() consultaria la red.
const refresher: () => BcvSnapshot = refresh;

void [snapshot, rate, usd, date, refresher];
