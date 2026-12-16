---
icon: material/server
---

# Server connections

PgDog provides real time statistics and information on all connections to PostgreSQL databases. They can be accessed by connecting to the [admin database](index.md) and running the `SHOW SERVERS` command:

=== "Admin database"

    ```
    SHOW SERVERS;
    ```

### Server information

The following information is returned for each connection from PgDog to a PostgreSQL database:

| Name                  | Description                                                                                                                           |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `pool_id`             | Identifier of the connection pool this server connection belongs to.                                                                  |
| `database`            | Name of the PostgreSQL database.                                                                                                      |
| `user`                | User used to connect to the database.                                                                                                 |
| `addr`                | IP address or DNS name of the server.                                                                                                 |
| `port`                | TCP port of the server.                                                                                                               |
| `state`               | Server connection state, e.g. `active`, `idle`, `idle in transaction`, etc.                                                           |
| `connect_time`        | Timestamp when the connection was established.                                                                                        |
| `request_time`        | Timestamp of the last request sent on this connection.                                                                                |
| `remote_pid`          | Process ID of the PostgreSQL backend process.                                                                                         |
| `client_id`           | Identifier of the client that used this server connection, if applicable.                                                             |
| `transactions`        | Number of transactions completed by this server connection.                                                                           |
| `queries`             | Number of queries executed by this server connection.                                                                                 |
| `rollbacks`           | Number of automatic rollbacks executed on this server connection by PgDog to clean up after clients that abandoned their transaction. |
| `prepared_statements` | Number of statements that are currently prepared on this server connection.                                                           |
| `healthchecks`        | Number of healthchecks executed on this server connection.                                                                            |
| `errors`              | Number of non-fatal errors this server connection has returned, e.g. syntax errors.                                                   |
| `bytes_received`      | Number of bytes received over the network by this server connection.                                                                  |
| `bytes_sent`          | Number of bytes sent over the network by this server connection.                                                                      |
| `last_sent`           | Protocol code of the last PostgreSQL protocol message sent on this server connection.                                                 |
| `last_received`       | Protocol code of the last PostgreSQL protocol message received on this server connection.                                             |
| `age`                 | How long ago this server connection was created, in ms.                                                                               |
| `application_name`    | Application name set on this server connection.                                                                                       |
