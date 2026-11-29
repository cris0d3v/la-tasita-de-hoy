const base = import.meta.env.BASE_URL;

export const withBase = (path: string) => `${base}${path.replace(/^\//, '')}`;

export const absoluteUrl = (path: string, site: URL | string) => new URL(path, site).href;
