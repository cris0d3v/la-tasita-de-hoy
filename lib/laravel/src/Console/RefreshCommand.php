<?php

declare(strict_types=1);

namespace BcvScraper\Laravel\Console;

use BcvScraper\Client;
use Illuminate\Console\Command;

final class RefreshCommand extends Command
{
    protected $signature = 'bcv:refresh';

    protected $description = 'Actualiza el snapshot del BCV respetando una consulta diaria';

    public function handle(): int
    {
        $snapshot = Client::refresh();
        $this->info('Snapshot actualizado: ' . ($snapshot['valueDate'] ?? 'sin fecha'));
        return self::SUCCESS;
    }
}
