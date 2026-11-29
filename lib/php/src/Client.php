<?php

declare(strict_types=1);

namespace BcvScraper;

use RuntimeException;

final class Client
{
    private const CODES = ['USD', 'EUR', 'CNY', 'TRY', 'RUB'];
    private const SOURCE = 'https://www.bcv.org.ve/';

    /** @var array<string, string> */
    private static array $options = [];

    public static function configure(array $options): void
    {
        self::$options = $options;
    }

    // ! Este cliente nunca abre HTTP: refresh() delega en core/bcv_core.py.
    public static function cachePath(): ?string
    {
        $file = self::option('cacheFile', 'BCV_CACHE_FILE', '');
        if ($file !== '') {
            return self::expand($file);
        }

        $dir = self::expand(self::option('cacheDir', 'BCV_CACHE_DIR', '~/.bcv-scraper/cache'));
        if (!is_dir($dir)) {
            return null;
        }

        $files = glob($dir . '/bcv-*.json') ?: [];
        $files = array_values(array_filter($files, static fn (string $f): bool =>
            (bool) preg_match('/^bcv-\d{4}-\d{2}-\d{2}\.json$/', basename($f))));
        rsort($files);
        return $files[0] ?? null;
    }

    public static function getSnapshot(?string $file = null): ?array
    {
        $path = $file !== null ? self::expand($file) : self::cachePath();
        if ($path === null || !is_file($path)) {
            return null;
        }

        $raw = @file_get_contents($path);
        if ($raw === false) {
            throw new RuntimeException('no se pudo leer el snapshot: ' . $path);
        }

        try {
            $data = json_decode($raw, true, 512, JSON_THROW_ON_ERROR);
        } catch (\JsonException $error) {
            throw new RuntimeException('snapshot JSON invalido: ' . $error->getMessage(), 0, $error);
        }

        return self::check($data);
    }

    public static function getRate(string $code, ?string $file = null): ?float
    {
        $snapshot = self::getSnapshot($file);
        if ($snapshot === null) {
            return null;
        }

        $key = strtoupper($code);
        return isset($snapshot['rates'][$key]) ? (float) $snapshot['rates'][$key] : null;
    }

    public static function getUsdRate(?string $file = null): ?float
    {
        return self::getRate('USD', $file);
    }

    public static function getValueDate(?string $file = null): ?string
    {
        $snapshot = self::getSnapshot($file);
        return $snapshot !== null && isset($snapshot['valueDate']) && is_string($snapshot['valueDate'])
            ? $snapshot['valueDate']
            : null;
    }

    public static function refresh(): ?array
    {
        $output = [];
        $status = 0;
        // ? BCV_CORE permite instalar sin el repo; BCV_FETCH_COMMAND lo sustituye.
        $command = self::option('fetchCommand', 'BCV_FETCH_COMMAND', '');
        if ($command !== '') {
            exec($command, $output, $status);
        } else {
            $python = self::option('python', 'BCV_PYTHON', PHP_OS_FAMILY === 'Windows' ? 'python' : 'python3');
            $core = self::corePath();
            exec(escapeshellarg($python) . ' ' . escapeshellarg($core) . ' refresh', $output, $status);
        }

        if ($status !== 0) {
            throw new RuntimeException('no se pudo actualizar el snapshot: ' . implode(' ', $output));
        }

        return self::getSnapshot();
    }

    private static function check(mixed $data): array
    {
        if (!is_array($data) || ($data['schemaVersion'] ?? null) !== 1 || ($data['source'] ?? null) !== self::SOURCE) {
            throw new RuntimeException('snapshot invalido');
        }

        $rates = $data['rates'] ?? null;
        if (!is_array($rates)) {
            throw new RuntimeException('tasas invalidas');
        }

        foreach (self::CODES as $code) {
            $value = $rates[$code] ?? null;
            if (!is_numeric($value) || (float) $value <= 0) {
                throw new RuntimeException('tasas invalidas');
            }
        }

        return $data;
    }

    private static function corePath(): string
    {
        $core = self::option('core', 'BCV_CORE', '');
        if ($core !== '') {
            return self::expand($core);
        }

        $dir = __DIR__;
        for ($i = 0; $i < 6; $i += 1) {
            $candidate = $dir . '/core/bcv_core.py';
            if (is_file($candidate)) {
                return $candidate;
            }
            $dir = dirname($dir);
        }

        throw new RuntimeException('no se encontro core/bcv_core.py; define BCV_CORE o BCV_FETCH_COMMAND');
    }

    private static function option(string $key, string $env, string $default): string
    {
        $value = self::$options[$key] ?? getenv($env);
        return is_string($value) && $value !== '' ? $value : $default;
    }

    private static function expand(string $path): string
    {
        $path = str_replace('\\', '/', $path);
        if (str_starts_with($path, '~/')) {
            $home = getenv('HOME') ?: getenv('USERPROFILE');
            if (is_string($home) && $home !== '') {
                $path = rtrim(str_replace('\\', '/', $home), '/') . substr($path, 1);
            }
        }

        if (!str_starts_with($path, '/') && !preg_match('/^[A-Za-z]:\//', $path)) {
            $path = str_replace('\\', '/', (string) getcwd()) . '/' . $path;
        }

        return $path;
    }
}
