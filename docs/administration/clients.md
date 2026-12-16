---
icon: material/account-multiple
---

# Client connections

PgDog provides real time statistics and information on all client connections. They can be accessed by connecting to the [admin database](index.md) and running the `SHOW CLIENTS` command:

=== "Admin database"

    ```
    SHOW CLIENTS;
    ```

### Client information

The following information is returned for each client connected to PgDog:

| Name                  | Description                                                                                                                                                                       |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`                  | Unique identifier of the client connection.                                                                                                                                       |
| `user`                | User name the client is connected as.                                                                                                                                             |
| `database`            | Database name the client is connected to.                                                                                                                                         |
| `addr`                | IP address of the client.                                                                                                                                                         |
| `port`                | TCP port client is connected from.                                                                                                                                                |
| `state`               | Real time client state, e.g. `active`, `idle`, etc.                                                                                                                               |
| `replication`         | Replication mode if applicable.                                                                                                                                                   |
| `connect_time`        | Timestamp when the client connected.                                                                                                                                              |
| `last_request`        | Timestamp of the last request from this client.                                                                                                                                   |
| `queries`             | Number of queries executed by this client.                                                                                                                                        |
| `transactions`        | Number of completed transactions executed by this client.                                                                                                                         |
| `transactions_2pc`    | Number of two-phase commit transactions executed by this client.                                                                                                                  |
| `wait_time`           | How long this client had to wait to get a connection from the pool. This value increases monotonically if the client is waiting for a pool that's too busy to serve transactions. |
| `query_time`          | Total time this client's queries took to run on a server.                                                                                                                         |
| `transaction_time`    | Total time this client's transactions took to execute on the server, including idle in transaction time.                                                                          |
| `bytes_received`      | Number of bytes received over the network from this client.                                                                                                                       |
| `bytes_sent`          | Number of bytes sent over the network to this client.                                                                                                                             |
| `errors`              | Number of errors received by this client, e.g. query syntax errors.                                                                                                               |
| `application_name`    | Application name set by the client.                                                                                                                                               |
| `locked`              | Whether the client connection is pinned because it used session-level Postgres features.                                                                                          |
| `prepared_statements` | Number of prepared statements created by this client.                                                                                                                             |
