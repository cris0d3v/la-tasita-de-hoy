<?php

declare(strict_types=1);

require __DIR__ . '/../src/Client.php';

use BcvScraper\Client;

function check(bool $ok, string $message): void
{
    if (!$ok) {
        fwrite(STDERR, "FAIL {$message}\n");
        exit(1);
    }
    echo "ok - {$message}\n";
}

$example = dirname(__DIR__, 3) . '/data/example-snapshot.json';
Client::configure(['cacheFile' => $example]);

check(Client::getSnapshot() !== null, 'getSnapshot lee el ejemplo');
check(abs((Client::getUsdRate() ?? 0) - 928.5454) < 0.000001, 'getUsdRate devuelve el valor correcto');
check(Client::getRate('EUR') !== null, 'getRate por codigo');
check(Client::getRate('XXX') === null, 'codigo desconocido devuelve null');
check(Client::getValueDate() === '2026-11-30', 'getValueDate lee la fecha valor');

$tmp = sys_get_temp_dir() . '/bcv-php-' . getmypid() . '.json';
copy($example, $tmp);
Client::configure([
    'cacheFile' => $tmp,
    'fetchCommand' => escapeshellarg(PHP_BINARY) . ' -v',
]);
check(Client::refresh() !== null, 'refresh delega sin abrir HTTP');
unlink($tmp);
