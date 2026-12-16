---
icon: material/cog
---

# Configuration

PgDog provides real time access to its current configuration values. They can be viewed by connecting to the [admin database](index.md) and running the `SHOW CONFIG` command:

=== "Admin database"

    ```
    SHOW CONFIG;
    ```

All configuration settings in [`pgdog.toml`](../configuration/pgdog.toml/general.md) will appear here. For a complete list, see the [reference](../configuration/pgdog.toml/general.md).
