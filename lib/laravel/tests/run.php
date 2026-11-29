<?php

declare(strict_types=1);

namespace Illuminate\Support {
    class ServiceProvider
    {
        public $app;

        public function __construct($app)
        {
            $this->app = $app;
        }

        public function mergeConfigFrom($path, $key): void
        {
        }

        public function publishes(array $paths, $group = null): void
        {
            $this->app->published = $paths;
        }

        public function commands(array $commands): void
        {
            $this->app->commands = $commands;
        }
    }
}

namespace Illuminate\Support\Facades {
    class Facade
    {
        protected static function getFacadeAccessor()
        {
            return '';
        }
    }
}

namespace Illuminate\Console {
    class Command
    {
        public const SUCCESS = 0;

        protected $signature;

        protected $description;

        public function info(string $message): void
        {
        }
    }
}

namespace {
    require dirname(__DIR__, 2) . '/php/src/Client.php';
    require __DIR__ . '/../src/Console/RefreshCommand.php';
    require __DIR__ . '/../src/Facades/BcvScraper.php';
    require __DIR__ . '/../src/BcvScraperServiceProvider.php';

    use BcvScraper\Client;
    use BcvScraper\Laravel\BcvScraperServiceProvider;
    use BcvScraper\Laravel\Console\RefreshCommand;
    use BcvScraper\Laravel\Facades\BcvScraper;

    function check(bool $ok, string $message): void
    {
        if (!$ok) {
            fwrite(STDERR, "FAIL {$message}\n");
            exit(1);
        }
        echo "ok - {$message}\n";
    }

    final class FakeConfig
    {
        public function __construct(private array $values)
        {
        }

        public function get(string $key, mixed $default = null): mixed
        {
            return $this->values[$key] ?? $default;
        }
    }

    final class FakeApp implements ArrayAccess
    {
        public array $singletons = [];
        public array $aliases = [];
        public array $published = [];
        public array $commands = [];

        public function __construct(private FakeConfig $config)
        {
        }

        public function offsetExists(mixed $offset): bool
        {
            return $offset === 'config';
        }

        public function offsetGet(mixed $offset): mixed
        {
            return $this->config;
        }

        public function offsetSet(mixed $offset, mixed $value): void
        {
        }

        public function offsetUnset(mixed $offset): void
        {
        }

        public function singleton(string $key, callable $factory): void
        {
            $this->singletons[$key] = $factory();
        }

        public function alias(string $abstract, string $alias): void
        {
            $this->aliases[$alias] = $abstract;
        }

        public function runningInConsole(): bool
        {
            return true;
        }

        public function configPath(string $file): string
        {
            return '/config/' . $file;
        }
    }

    $example = dirname(__DIR__, 3) . '/data/example-snapshot.json';
    $app = new FakeApp(new FakeConfig([
        'bcv-scraper' => [
            'cache_file' => $example,
            'fetch_command' => escapeshellarg(PHP_BINARY) . ' -v',
        ],
    ]));

    $provider = new BcvScraperServiceProvider($app);
    $provider->register();
    $provider->boot();

    check(abs((Client::getUsdRate() ?? 0) - 928.5454) < 0.000001, 'provider aplica la configuracion');
    check(isset($app->singletons['bcv-scraper']), 'provider registra el servicio');
    check($app->commands === [RefreshCommand::class], 'provider registra el comando Artisan');
    check($app->published !== [], 'provider publica la configuracion');

    $accessor = new ReflectionMethod(BcvScraper::class, 'getFacadeAccessor');
    check($accessor->invoke(null) === 'bcv-scraper', 'facade expone el acceso');
    check(abs((BcvScraper::getUsdRate() ?? 0) - 928.5454) < 0.000001, 'facade lee la tasa');
    check((new RefreshCommand())->handle() === 0, 'bcv:refresh delega sin abrir HTTP');
}
