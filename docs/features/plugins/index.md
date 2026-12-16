---
icon: material/power-plug
---

# Plugins overview

PgDog comes with a powerful plugin system that allows you to customize the query routing behavior. Plugins are written in Rust, compiled into shared libraries, and loaded at runtime.

## Building a plugin

A plugin is a Rust library, with the crate type `cdylib`, which compiles it into a shared library. To create a PgDog plugin, you need two dependencies:

1. `pgdog-plugin` crate, which you can get from our [GitHub](https://github.com/pgdogdev/pgdog) repository
2. `pg_raw_parse` crate, which can be used to parse SQL statements PgDog receives, if the parser is enabled

##### Example

```toml title="Cargo.toml"
[lib]
crate-type = ["cdylib"]

[dependencies]
pgdog-plugin = { git = "https://github.com/pgdogdev/pgdog.git", tag = "v0.1.68" }
pg_raw_parse = { git = "https://github.com/pgdogdev/pg_raw_parse.git", rev = "a4784fc603563d3db8e9f381347f039f39b1dd85" }
```

!!! note "Compatibility"

    Make sure both `pgdog-plugin` and `pg_raw_parse` are pinned to the same version of PgDog as you're running in production.

## Plugin interface

A plugin is a Rust type that implements the [`Plugin` trait](https://github.com/pgdogdev/pgdog/blob/b3b198a4734bd66a4cc9b6472706863d69b4ad6b/pgdog-plugin/src/plugin.rs#L53). Most methods are optional, but implementing at least some of them is required for the plugin to do something useful.

##### Example

```rust title="src/lib.rs"
use pgdog_plugin::prelude::*;

struct MyPlugin;

pgdog_plugin::plugin!(MyPlugin);

impl Plugin for MyPlugin {
    extern "C-unwind" fn version() -> PdStr<'static> {
        env!("CARGO_PKG_VERSION").into()
    }
}
```

### Methods

`version()` is the only required method. It returns the plugin's own version, which PgDog logs at startup. The following methods are optional and belong in the same `impl Plugin` block.

### `init`

The `init` method is called by PgDog at startup when the plugin is loaded. The method is called only once, so it can be used to initialize some global state, e.g., external database connections, logging formatting or a cache.

```rust
impl Plugin for MyPlugin {
    extern "C-unwind" fn init() {
        // Initialization code.
    }
}
```

### `config`

The `config` method is called by PgDog when it loads the plugin's configuration file. The file is provided as text and the plugin is responsible for deserialization.

```rust
use pgdog_plugin::Config;

impl Plugin for MyPlugin {
    extern "C-unwind" fn config(config: Config<'_>) -> bool {
        todo!()
    }
}
```

The `Config` struct has the following fields:

| Field           | Type    | Description                                                                                                 |
| --------------- | ------- | ----------------------------------------------------------------------------------------------------------- |
| `plugin_config` | `PdStr` | Path to the plugin's configuration [file](../../configuration/pgdog.toml/plugins.md#config), if configured. |
| `log_level`     | `PdStr` | PgDog's configured log level, e.g., `INFO`.                                                                 |
| `log_json`      | `bool`  | `true` if PgDog uses JSON logging.                                                                          |

### `route`

The `route` method is the main reason for writing plugins. It is called by PgDog every time a query is executed and can return a custom route, changing where the query is sent by the proxy.

```rust
impl Plugin for MyPlugin {
    fn route(context: Context<'_>) -> Route {
        todo!()
    }
}
```

The following information is provided by PgDog to the plugin in the `Context` struct:

| Field            | Type                                                                                           | Description                                                                                                                |
| ---------------- | ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `query`          | `pg_raw_parse::nodes::RawStmt`                                                                 | SQL statement parsed by PgDog's query parser.                                                                              |
| `params`         | [`Parameters<'_>`](https://github.com/pgdogdev/pgdog/blob/main/pgdog-plugin/src/parameters.rs) | Parameter values, incl. their format codes, if any. This will be empty if the query is executed using the simple protocol. |
| `shards`         | `u64`                                                                                          | Number of shards configured in `pgdog.toml` for the database.                                                              |
| `has_primary`    | `bool`                                                                                         | Whether the configuration has a primary database.                                                                          |
| `has_replicas`   | `bool`                                                                                         | Whether the configuration has replica databases.                                                                           |
| `in_transaction` | `bool`                                                                                         | Whether the statement is executed inside a transaction.                                                                    |
| `write_override` | `bool`                                                                                         | PgDog determined that the statement should go to the primary. The plugin is free to override this decision.                |

Using the information above, the plugin can choose to return a custom query route, overriding PgDog's decision, or to do nothing and let PgDog route the query as before.

Plugins that are used for monitoring or logging queries typically return the default `Route`, which doesn't impact what PgDog does with the query.

### Routing queries

The `Route` struct has the following constructor:

```rust
let route = Route::new(shard, read_write);
```

The `shard` argument is of type `Shard`, while `read_write` is of type `ReadWrite`:

```rust
// Query is sent to shard 0.
let shard = Shard::Direct(0);
// Query is sent to all shards.
let shard = Shard::All;
// Plugin doesn't know, PgDog will use its own decision.
let shard = Shard::Unknown;

// The query is a read and will be sent to a replica, depending on load balancer settings.
let read_write = ReadWrite::Read;
// The query is a write and will be sent to a primary.
let read_write = ReadWrite::Write;
// Plugin doesn't know, PgDog will use its own decision.
let read_write = ReadWrite::Unknown;
```

### Blocking queries

In addition to routing queries, plugins can be used to block them from executing on the database. This can be used to enforce some kind of multi-tenant boundary or other security or performance concerns.

To block a query, a plugin can return the following `Route`:

```rust
let block = Route::block();
```

### `fini`

The `fini` method is called once when PgDog is shutting down. It can be used to send some kind of telemetry to an external system or to perform some last minute cleanup.

```rust
impl Plugin for MyPlugin {
    extern "C-unwind" fn fini() {
        // Perform cleanup.
    }
}
```

!!! note "Synchronous execution"

    The `fini` method is synchronous and PgDog will **wait** for it to return before continuing its shutdown procedure. Therefore, if not carefully used, `fini` can block PgDog's graceful shutdown.

## Loading plugins

Compiled plugins (shared libraries, i.e., `.so` files) should be placed in the current working directory where PgDog is running or in system paths where shared libraries are typically loaded from, e.g., `/usr/lib` or `/usr/local/lib`, or any directory listed in `LD_LIBRARY_PATH` on Linux, and `DYLD_LIBRARY_PATH` on macOS.

For each plugin you want PgDog to load at runtime, add it to [`pgdog.toml`](../../configuration/pgdog.toml/plugins.md), for example:

```toml
[[plugins]]
name = "my_plugin"
```

The `name` argument should be the name of the shared library, e.g., `my_plugin` should be compiled as `libmy_plugin.so`. Cargo will automatically do this, if configured correctly, so you only need to make sure the name of the plugin matches the name of the Cargo project used to write it.

### Compatibility

PgDog and its plugins share Rust data types. PgDog will check the version of the `pgdog-plugin` crate used by the plugin and the version of the Rust compiler used to build it, at runtime.

If either doesn't match what PgDog uses, the plugin will not be loaded.

Both versions appear in PgDog's startup log and in the output of `SHOW VERSION` in the [admin database](../../administration/index.md), for example:

```
INFO: 🐕 PgDog Enterprise v0.1.61-v2026-10-09-1459 [main@7fca29d, pgdog-plugin 0.5.0, rustc 1.96.0 (ac68faa20 2026-05-25)]
```
