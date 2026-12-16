---
icon: material/content-copy
---

# Postgres replication

PgDog provides a real time view into PostgreSQL replication for the purposes of monitoring [replication delay](../features/load-balancer/replication-failover.md#replication) and performing query traffic [failover](../features/load-balancer/replication-failover.md#failover).

You can view this data by connecting to the [admin](index.md) database and running this query:

=== "Admin database"

    ```
    SHOW REPLICATION;
    ```

The following information is returned for each database:

| Name                | Description                                                                                                                  |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `id`                | Connection pool identifier matching pools in [`SHOW POOLS`](pools.md).                                                       |
| `database`          | Name of the PostgreSQL database.                                                                                             |
| `user`              | Name of the user used to connect to PostgreSQL.                                                                              |
| `addr`              | IP address or DNS name of the server.                                                                                        |
| `port`              | TCP port of the server.                                                                                                      |
| `shard`             | Shard number of the database. For unsharded databases, this will be zero.                                                    |
| `role`              | Database topology role, either `primary` or `replica`.                                                                       |
| `replica_lag`       | Replication lag in milliseconds. This, and all following columns, will be NULL if replication lag is not monitored by PgDog. |
| `pg_lsn`            | Current LSN (Log Sequence Number) of the database.                                                                           |
| `lsn_age`           | Time since the last transaction in milliseconds.                                                                             |
| `pg_is_in_recovery` | Whether the database is in recovery mode as determined by `SELECT pg_is_in_recovery()`.                                      |
