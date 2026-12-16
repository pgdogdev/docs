---
icon: material/account-group
---

# Connected clients

PgDog keeps track of the total number of clients connected to it. If you only need the count, you can get it by connecting to the [admin database](index.md) and running the `SHOW CONNECTED_CLIENTS` command.

To inspect individual client connections and their statistics, use the [`SHOW CLIENTS`](clients.md) command instead.

=== "Admin database"

    ```
    SHOW CONNECTED_CLIENTS;
    ```

=== "Output"

    The command returns a single row with the current count of connected clients:

    ```
     connected_clients
    -------------------
                     4
    (1 row)
    ```
