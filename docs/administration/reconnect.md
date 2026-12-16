---
icon: material/connection
---

# Reconnecting databases

The `RECONNECT` admin database command is used to re-create server connections from PgDog to PostgreSQL. This command is the logical opposite of [`RELOAD`](reload.md), i.e., the configuration used to create database connections stays the same.

=== "Admin database"

    ```
    RECONNECT;
    ```

All idle connections are closed immediately. If any of the connection pools have a [`min_pool_size`](../configuration/pgdog.toml/general.md#min_pool_size) setting configured, the connection pools will be repopulated with server connections.

## Reloading the schema

Reconnecting also reloads the [schema cache](../features/sharding/schema_management/cache.md), so changes to the database schema (e.g., new tables or columns) can be picked up without restarting PgDog.
