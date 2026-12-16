---
icon: material/chart-bar
---

# Pool statistics

PgDog provides real-time statistics for each connection pool. You can view them by connecting to the [admin database](index.md) and running the `SHOW STATS` command:

=== "Admin database"

    ```
    SHOW STATS;
    ```

Statistics are returned for each connection pool, identified by its database, user, address, port, shard, and role.

Columns prefixed with `total_` are cumulative totals, while columns prefixed with `avg_` are averages calculated every [`stats_period`](../configuration/pgdog.toml/general.md#stats_period).

| Name                            | Description                                                                                                                                      |
| ------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `database`                      | Name of the PostgreSQL database.                                                                                                                 |
| `user`                          | User name used to connect to the database.                                                                                                       |
| `addr`                          | IP address or DNS name of the PostgreSQL server.                                                                                                 |
| `port`                          | TCP port of the PostgreSQL server.                                                                                                               |
| `shard`                         | Shard number of the database.                                                                                                                    |
| `role`                          | Database role, i.e., `primary` or `replica`.                                                                                                     |
| `total_xact_count`              | Total number of committed transactions in this connection pool.                                                                                  |
| `total_xact_2pc_count`          | Total number of transactions committed with two-phase commit in this connection pool.                                                            |
| `total_query_count`             | Total number of queries executed in this connection pool.                                                                                        |
| `total_server_assignment_count` | Total number of times a server connection was assigned to a client in this connection pool. In transaction mode, this equals `total_xact_count`. |
| `total_received`                | Total number of bytes received from server connections in this connection pool.                                                                  |
| `total_sent`                    | Total number of bytes sent to server connections in this connection pool.                                                                        |
| `total_xact_time`               | Total duration of all transactions in this connection pool.                                                                                      |
| `total_idle_xact_time`          | Total time spent idle inside transactions in this connection pool.                                                                               |
| `total_query_time`              | Total time spent executing queries in this connection pool.                                                                                      |
| `total_wait_time`               | Total time clients spent waiting for a connection in this connection pool.                                                                       |
| `total_server_parse_count`      | Total number of `Parse` protocol messages sent to server connections in this connection pool.                                                    |
| `total_bind_count`              | Total number of `Bind` protocol messages sent to server connections in this connection pool.                                                     |
| `total_close_count`             | Total number of `Close` protocol messages sent to server connections in this connection pool.                                                    |
| `total_errors`                  | Total number of network-related errors detected on server connections in this connection pool.                                                   |
| `total_checkout_timeouts`       | Total number of clients that timed out waiting for a connection in this connection pool.                                                         |
| `total_cleaned`                 | Total number of server connections cleaned after a dirty session in this connection pool.                                                        |
| `total_rollbacks`               | Total number of automatic rollbacks performed to clean up unfinished transactions in this connection pool.                                       |
| `total_idle_xact_timeouts`      | Total number of server connections terminated by PostgreSQL due to an idle-in-transaction timeout (`25P03`) in this connection pool.             |
| `total_connect_time`            | Total time spent creating server connections in this connection pool.                                                                            |
| `total_connect_count`           | Total number of attempted server connection creations in this connection pool.                                                                   |
| `total_reads`                   | Total number of read transactions in this connection pool.                                                                                       |
| `total_writes`                  | Total number of write transactions in this connection pool.                                                                                      |
| `total_auth_attempts`           | Total number of password authentication attempts in this connection pool.                                                                        |
| `total_rows_inserted`           | Total number of rows reported affected by `INSERT` commands in this connection pool.                                                             |
| `total_rows_updated`            | Total number of rows reported affected by `UPDATE` commands in this connection pool.                                                             |
| `total_rows_deleted`            | Total number of rows reported affected by `DELETE` commands in this connection pool.                                                             |
| `total_rows_copied`             | Total number of rows reported by `COPY` commands in this connection pool.                                                                        |
| `total_tables_created`          | Total number of tables created by successfully executed parsed statements in this connection pool.                                               |
| `total_tables_dropped`          | Total number of tables dropped by successfully executed parsed statements in this connection pool.                                               |
| `total_ddl_commands`            | Total number of successfully executed DDL commands identified by the query parser in this connection pool.                                       |
| `total_dml_commands`            | Total number of successfully executed DML commands identified by the query parser in this connection pool.                                       |
| `avg_xact_count`                | Average number of committed transactions per second in this connection pool.                                                                     |
| `avg_xact_2pc_count`            | Average number of two-phase commit transactions per second in this connection pool.                                                              |
| `avg_query_count`               | Average number of queries executed per second in this connection pool.                                                                           |
| `avg_server_assignment_count`   | Average number of server connection assignments per second in this connection pool.                                                              |
| `avg_received`                  | Average number of bytes received from server connections per second in this connection pool.                                                     |
| `avg_sent`                      | Average number of bytes sent to server connections per second in this connection pool.                                                           |
| `avg_xact_time`                 | Average transaction duration in this connection pool.                                                                                            |
| `avg_idle_xact_time`            | Average time spent idle inside transactions in this connection pool.                                                                             |
| `avg_query_time`                | Average query duration in this connection pool.                                                                                                  |
| `avg_wait_time`                 | Average time clients spent waiting for a connection in this connection pool.                                                                     |
| `avg_server_parse_count`        | Average number of `Parse` protocol messages sent to server connections per second in this connection pool.                                       |
| `avg_bind_count`                | Average number of `Bind` protocol messages sent to server connections per second in this connection pool.                                        |
| `avg_close_count`               | Average number of `Close` protocol messages sent to server connections per second in this connection pool.                                       |
| `avg_errors`                    | Average number of network-related errors detected per second in this connection pool.                                                            |
| `avg_checkout_timeouts`         | Average number of checkout timeouts per second in this connection pool.                                                                          |
| `avg_cleaned`                   | Average number of cleaned server connections per second in this connection pool.                                                                 |
| `avg_rollbacks`                 | Average number of automatic rollbacks per second in this connection pool.                                                                        |
| `avg_idle_xact_timeouts`        | Average number of idle-in-transaction timeouts per second in this connection pool.                                                               |
| `avg_connect_time`              | Average time spent creating a server connection in this connection pool.                                                                         |
| `avg_connect_count`             | Average number of attempted server connection creations per second in this connection pool.                                                      |
| `avg_reads`                     | Average number of read transactions per transaction in this connection pool.                                                                     |
| `avg_writes`                    | Average number of write transactions per transaction in this connection pool.                                                                    |
| `avg_auth_attempts`             | Average number of password authentication attempts per second in this connection pool.                                                           |
| `avg_rows_inserted`             | Average number of inserted rows per second in this connection pool.                                                                              |
| `avg_rows_updated`              | Average number of updated rows per second in this connection pool.                                                                               |
| `avg_rows_deleted`              | Average number of deleted rows per second in this connection pool.                                                                               |
| `avg_rows_copied`               | Average number of copied rows per second in this connection pool.                                                                                |
| `avg_tables_created`            | Average number of tables created per second in this connection pool.                                                                             |
| `avg_tables_dropped`            | Average number of tables dropped per second in this connection pool.                                                                             |
| `avg_ddl_commands`              | Average number of DDL commands executed per second in this connection pool.                                                                      |
| `avg_dml_commands`              | Average number of DML commands executed per second in this connection pool.                                                                      |

## OpenMetrics

All of these statistics are also available via [OpenMetrics](../features/metrics.md).
