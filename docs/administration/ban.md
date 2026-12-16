---
icon: material/database-off
---

# Banning databases

PgDog automatically removes databases from the load balancer when they fail [health checks](../features/load-balancer/healthchecks.md). However, you can also remove a database from the load balancer manually by running the `BAN` command in the [admin database](index.md).

This is useful for maintenance or troubleshooting, when you want PgDog to stop sending read (i.e., `SELECT`) queries to a database even though it's still reachable.

## Banning a database

A connection pool is identified by its identifier from the [`SHOW POOLS`](pools.md) admin command. To ban a specific pool, first get its ID from `SHOW POOLS` and pass it to the `BAN` command, for example:

=== "Admin database"

    ```
    BAN 4;
    ```

This removes the pool with the specified identifier from the load balancer. Once banned, all idle server connections in the pool are closed.

## Restoring traffic

To undo a manual ban, you can use the `UNBAN` command, by executing it with the same pool identifier used to [ban](#banning-a-database) it:

=== "Admin database"

    ```
    UNBAN 4;
    ```

As soon as the command is executed, the database becomes eligible to serve queries and regular pool maintenance tasks will start maintaining a [minimum](../configuration/pgdog.toml/general.md#min_pool_size) number of idle connections.

### Health check bans

The `UNBAN` command only removes manual bans. Bans applied automatically by health checks are managed by the load balancer and expire according to the [`ban_timeout`](../configuration/pgdog.toml/general.md#ban_timeout) setting.
