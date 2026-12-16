---
icon: material/security
---

# Admin database settings

Admin database settings control access to the [admin](../../administration/index.md) database which contains real time statistics about internal operations of PgDog. For example:

=== "pgdog.toml"

    ```toml
    [admin]
    password = "hunter2"
    ```

=== "users.toml"

    !!! info "Secrets storage"

        The `[admin]` section can be supplied in both `pgdog.toml` and `users.toml`, the latter typically being encrypted-at-rest.

    ```toml
    [admin]
    password = "hunter2"
    ```

=== "Helm chart"

    ```yaml
    adminPassword: "hunter2"
    ```

### `name`

Admin database name.

Default: **`admin`**

### `user`

User allowed to connect to the admin database. This user doesn't have
to be configured in `users.toml`.

Default: **`admin`**

### `password`

!!! note "Required"

    If a password is not configured, a random value will be generated at startup, effectively disabling
    access to the admin database.

Password the user needs to provide when connecting to the admin database.

Default: **none** (required)
