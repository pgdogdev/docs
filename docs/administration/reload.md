---
icon: material/reload
---

# Reloading configuration

PgDog can reload its [configuration](../configuration/index.md) at runtime without restarting (a.k.a. "hot reloading"). This lets you change most settings without breaking client connections or transactions.

Configuration reloading can be triggered with the `RELOAD` command in the [admin database](index.md), or by sending a `SIGHUP` signal to the PgDog process:

=== "Admin database"

    ```
    RELOAD;
    ```

=== "Process signal"

    ```bash
    kill -HUP pgdog
    ```

Most settings take effect immediately. Settings [marked](../configuration/pgdog.toml/general.md) as requiring a restart only apply after PgDog is restarted.

## Safety

PgDog loads and validates [`pgdog.toml`](../configuration/pgdog.toml/general.md) and [`users.toml`](../configuration/users.toml/users.md) from disk every time configuration is reloaded. If any of the config files are invalid, e.g., due to a syntax error, the reload operation is aborted and PgDog will continue to use its currently loaded config.

## Force-reload

The `FORCE_RELOAD` admin command is a variant of `RELOAD` except, in addition to reloading configuration, it also immediately disconnects all clients with in-flight transactions.

This is useful when you need the configuration to take effect immediately, e.g., due to some database topology change, and you don't want any in-flight queries to finish against previously configured databases.

=== "Admin database"

    ```
    FORCE_RELOAD;
    ```

This command behaves the same as `RELOAD` in all other aspects, including making sure the configuration files are valid before loading them into PgDog's memory.
