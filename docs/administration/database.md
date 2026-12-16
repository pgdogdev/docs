---
icon: material/database
---

# Admin database

## Statistics

The following admin database commands can be used to fetch real-time statistics on PgDog connection pooling operations.

| Command                                          | Description                                                           |
| ------------------------------------------------ | --------------------------------------------------------------------- |
| [`SHOW CLIENTS`](clients.md)                     | [Clients](clients.md) connected to PgDog with real time statistics.   |
| [`SHOW CONNECTED_CLIENTS`](connected-clients.md) | Show the total count of connected clients.                            |
| [`SHOW SERVERS`](servers.md)                     | [Server](servers.md) connections made by PgDog to PostgreSQL.         |
| [`SHOW POOLS`](pools.md)                         | [Connection pools](pools.md) used to multiplex clients and servers.   |
| [`SHOW CONFIG`](config.md)                       | Currently loaded [configuration](config.md) values from `pgdog.toml`. |
| [`SHOW STATS`](stats.md)                         | Connection pool [statistics](stats.md).                               |

## Administrative actions

The following commands can be used to control PgDog behavior at runtime.

| Command                              | Description                                                                                                      |
| ------------------------------------ | ---------------------------------------------------------------------------------------------------------------- |
| [`RELOAD`](reload.md)                | Reload configuration from disk.                                                                                  |
| [`FORCE_RELOAD`](reload.md#force-reload) | Reload configuration from disk and terminate any active connections and in-flight transactions.             |
| [`RECONNECT`](reconnect.md)          | Re-create all server connections using existing configuration.                                                   |
| `PAUSE`                              | Pause all pools, making clients wait until pools are resumed.                                                    |
| `RESUME`                             | Resume all pools. Clients are able to check out connections again.                                               |
| [`BAN`](ban.md)                      | Remove one or all connection pools from the load balancer.                                                       |
| [`UNBAN`](ban.md)                    | Return manually banned connection pools to the load balancer.                                                    |
| [`MAINTENANCE`](maintenance_mode.md) | Pause all queries to synchronize configuration changes across multiple instances of PgDog.                       |
| [`SHOW REPLICATION`](replication.md) | Show the status of PostgreSQL replication for each database, including replica lag, as currently known by PgDog. |

## Prepared statements

The following admin commands provide a real-time view into PgDog's [prepared statements](../features/connection-pooler/prepared-statements.md) machinery.

| Command            | Description                                                                   |
| ------------------ | ----------------------------------------------------------------------------- |
| `SHOW PREPARED`    | List prepared statements currently in the global cache.                       |
| `SHOW QUERY_CACHE` | List prepared statements currently in the query cache used for query routing. |

## Sharding

The following admin database commands can be used to control PgDog [resharding](../features/sharding/resharding/index.md) machinery.

| Command                                                    | Description                                                                                        |
| ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| [`RESHARD`](../features/sharding/resharding/index.md)      | Reshard a database and cut over traffic automatically.                                             |
| [`COPY_DATA`](../features/sharding/resharding/move.md)     | Copy and reshard data to a destination cluster and stream row changes in real-time.                |
| [`SCHEMA_SYNC`](../features/sharding/resharding/schema.md) | Synchronize schema between source and destination databases.                                       |
| `REPLICATE`                                                | Stream changes from source to destination without copying data first.                              |
| [`CUTOVER`](../features/sharding/resharding/cutover.md)    | Cut traffic over to the destination cluster for the current replication stream.                    |
| [`SHOW TASKS`](tasks.md)                                   | List background tasks, i.e., resharding, copy, replication, schema sync, and their current status. |
| [`STOP_TASK`](tasks.md#stopping-a-task)                    | Abort a background task.                                                                           |
