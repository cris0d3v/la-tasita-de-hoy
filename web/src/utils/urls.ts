const rawBase = import.meta.env.BASE_URL;

export const baseUrl = rawBase.endsWith('/') ? rawBase : `${rawBase}/`;

export const withBase = (path: string) => `${baseUrl}${path.replace(/^\//, '')}`;

export const absoluteUrl = (path: string, site: URL | string) => new URL(path, site).href;
