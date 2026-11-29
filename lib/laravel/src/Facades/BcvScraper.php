<?php

declare(strict_types=1);

namespace BcvScraper\Laravel\Facades;

use BcvScraper\Client;
use Illuminate\Support\Facades\Facade;

final class BcvScraper extends Facade
{
    protected static function getFacadeAccessor(): string
    {
        return 'bcv-scraper';
    }

    public static function getSnapshot(?string $file = null): ?array
    {
        return Client::getSnapshot($file);
    }

    public static function getRate(string $code, ?string $file = null): ?float
    {
        return Client::getRate($code, $file);
    }

    public static function getUsdRate(?string $file = null): ?float
    {
        return Client::getUsdRate($file);
    }

    public static function getValueDate(?string $file = null): ?string
    {
        return Client::getValueDate($file);
    }

    public static function refresh(): ?array
    {
        return Client::refresh();
    }
}
