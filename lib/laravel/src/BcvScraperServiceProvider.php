<?php

declare(strict_types=1);

namespace BcvScraper\Laravel;

use BcvScraper\Client;
use BcvScraper\Laravel\Console\RefreshCommand;
use Illuminate\Support\ServiceProvider;

final class BcvScraperServiceProvider extends ServiceProvider
{
    private const OPTION_MAP = [
        'cache_file' => 'cacheFile',
        'cache_dir' => 'cacheDir',
        'fetch_command' => 'fetchCommand',
        'python' => 'python',
        'core' => 'core',
    ];

    public function register(): void
    {
        $this->mergeConfigFrom(__DIR__ . '/../config/bcv-scraper.php', 'bcv-scraper');

        $config = $this->app['config']->get('bcv-scraper', []);
        $options = [];
        foreach (self::OPTION_MAP as $key => $name) {
            $value = is_array($config) ? ($config[$key] ?? null) : null;
            if (is_string($value) && $value !== '') {
                $options[$name] = $value;
            }
        }
        Client::configure($options);

        $this->app->singleton('bcv-scraper', static fn (): Client => new Client());
        $this->app->alias('bcv-scraper', Client::class);
    }

    public function boot(): void
    {
        if ($this->app->runningInConsole()) {
            $this->publishes([
                __DIR__ . '/../config/bcv-scraper.php' => $this->app->configPath('bcv-scraper.php'),
            ], 'bcv-scraper-config');
            $this->commands([RefreshCommand::class]);
        }
    }
}
