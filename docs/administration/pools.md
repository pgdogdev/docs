---
icon: material/pool
---

# Connection pools

PgDog provides real time statistics and information on its connection pools. You can view them by connecting to the [admin database](index.md) and running the `SHOW POOLS` command:

=== "Admin database"

    ```
    SHOW POOLS;
    ```

### Pool information

The following information is returned for each connection pool (user/database pair) managed by PgDog:

| Name           | Description                                                                                                                                                                                                                                                     |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`           | Unique ID for the connection pool. A connection pool gets a new id for each configuration [reload](reload.md).                                                                                                                                                  |
| `database`     | Name of the PostgreSQL database.                                                                                                                                                                                                                                |
| `user`         | Name of the user used to connect to PostgreSQL.                                                                                                                                                                                                                 |
| `addr`         | IP address or DNS name of the PostgreSQL server.                                                                                                                                                                                                                |
| `port`         | TCP port of the PostgreSQL server.                                                                                                                                                                                                                              |
| `shard`        | Shard number. For unsharded databases, this will always be zero.                                                                                                                                                                                                |
| `role`         | Database topology role, i.e., `primary` or `replica`. If set to `auto`, the role hasn't been [discovered](../features/load-balancer/replication-failover.md) yet.                                                                                                           |
| `cl_waiting`   | Number of clients waiting for a connection from this pool.                                                                                                                                                                                                      |
| `sv_idle`      | Number of idle server connections in the pool.                                                                                                                                                                                                                  |
| `sv_active`    | Number of checked out (used by clients) server connections in the pool.                                                                                                                                                                                         |
| `sv_idle_xact` | Number of idle-in-transaction server connections in the pool.                                                                                                                                                                                                   |
| `sv_total`     | Total number of server connections in the pool.                                                                                                                                                                                                                 |
| `maxwait`      | How long the first (oldest) client in the queue has waited, in seconds.                                                                                                                                                                                         |
| `maxwait_us`   | Microsecond part of the `maxwait` value.                                                                                                                                                                                                                        |
| `pool_mode`    | Connection pooling mode, i.e., `transaction` or `session`.                                                                                                                                                                                                      |
| `paused`       | The pool is paused and won't issue connections until resumed.                                                                                                                                                                                                   |
| `banned`       | The pool is blocked by a [healthcheck](../features/load-balancer/healthchecks.md) or an admin database [command](ban.md) from serving more clients.                                                                                                               |
| `healthy`      | Whether the pool is healthy.                                                                                                                                                                                                                                    |
| `errors`       | Number of connections returned to the pool in a bad state, e.g. network connectivity broken.                                                                                                                                                                    |
| `re_synced`    | Number of connections that have been [re-synchronized](../features/connection-pooler/connection-recovery.md) because they were abandoned by clients in the middle of a protocol exchange.                                                                                  |
| `out_of_sync`  | Number of connections returned to the pool by clients that left it in a bad state, e.g. by issuing a query and not waiting for the result. If [connection recovery](../features/connection-pooler/connection-recovery.md) is enabled, this should be equal to `re_synced`. |
| `force_closed` | Number of connections force closed by PgDog.                                                                                                                                                                                                                    |
| `online`       | Whether the pool is online and can serve queries. Offline pools are removed very quickly, so `false` here would indicate a bug in PgDog.                                                                                                                        |
| `schema_admin` | Whether this connection pool is used for [schema synchronization](../features/sharding/schema_management/index.md).                                                                                                                                                 |
