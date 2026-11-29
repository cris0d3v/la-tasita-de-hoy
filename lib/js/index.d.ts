// * Tipos publicos del snapshot; currencies validas y estructura inmutable.
export type CurrencyCode = 'USD' | 'EUR' | 'CNY' | 'TRY' | 'RUB';

export interface BcvSnapshot {
  schemaVersion: 1;
  source: 'https://www.bcv.org.ve/';
  fetchedAt: string;
  valueDate: string;
  currency: 'VES';
  unit: 'Bs por unidad';
  rates: Record<CurrencyCode, number>;
}

export declare function cachePath(): string | null;
export declare function getSnapshot(file?: string | null): BcvSnapshot | null;
export declare function getRate(code: CurrencyCode | string, file?: string | null): number | null;
export declare function getUsdRate(file?: string | null): number | null;
export declare function getValueDate(file?: string | null): string | null;
export declare function refresh(): BcvSnapshot;
