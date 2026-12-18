---
icon: material/bug
---

# Client drivers compatibility

PgDog is generally compatible with all PostgreSQL client drivers. Some of them are used heavily in production by our customers and users, and we know them to work well. Others, less so, but they are generally expected to be compatible. A lot of them are tested in our [CI](https://github.com/pgdogdev/pgdog/tree/main/integration).

Some drivers have known compatibility or performance issues, [documented below](#known-issues).

## Client drivers

| Driver                  | Status                          | Limitations                                                                                                |
| ----------------------- | ------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `psycopg` (Python)      | :material-check-circle-outline: | None.                                                                                                      |
| `psycopg2` (Python)     | :material-check-circle-outline: | Fully compatible but has some [performance constraints](#psycopg2).                                        |
| `asyncpg` (Python)      | :material-check-circle-outline: | None.                                                                                                      |
| Django (Python)         | :material-check-circle-outline: | `QuerySet.iterator()` needs a [setting](#django) in transaction mode.                                      |
| `ruby-pg` (Ruby)        | :material-check-circle-outline: | None.                                                                                                      |
| `node-postgres` (Node)  | :material-check-circle-outline: | None.                                                                                                      |
| Postgres.js (Node)      | :material-check-circle-outline: | None.                                                                                                      |
| Prisma (Node)           | :material-check-circle-outline: | Generates a lot of unique prepared statements, consider limiting the [prepared statements cache](#prisma). |
| Sequelize (Node)        | :material-check-circle-outline: | Uses `node-postgres` under the hood, no limitations.                                                       |
| PDO (PHP)               | :material-check-circle-outline: | None.                                                                                                      |
| SQLx (Rust)             | :material-check-circle-outline: | None.                                                                                                      |
| `tokio_postgres` (Rust) | :material-check-circle-outline: | None.                                                                                                      |
| `pgx` (Go)              | :material-check-circle-outline: | None.                                                                                                      |
| `lib/pq` (Go)           | :material-check-circle-outline: | None.                                                                                                      |
| `sqlx` (Go)             | :material-check-circle-outline: | Uses `pgx` under the hood, no limitations.                                                                 |
| `libpq` (C/C++)         | :material-check-circle-outline: | None.                                                                                                      |
| JDBC (Java)             | :material-check-circle-outline: | [Manual routing](features/load-balancer/manual-routing.md) requires a bit of [tweaking](#jdbc).            |

## Known issues

Some PostgreSQL client drivers have some performance or compatibility issues with PgDog. Most of them are only relevant if you're using [load balancing](features/load-balancer/index.md) or [sharding](features/sharding/index.md).

### Django

Django uses a server-side cursor for [`QuerySet.iterator()`](https://docs.djangoproject.com/en/stable/ref/models/querysets/#iterator). In autocommit mode, which is the Django default, the cursor is declared `WITH HOLD` and stays open on the server connection that created it. In transaction mode, PgDog can send the next `FETCH` to a different server connection, where the cursor doesn't exist:

```
django.db.utils.ProgrammingError: cursor "_django_curs_..._sync_1" does not exist
```

This only happens when other clients use the pool at the same time, so it's easy to miss in development. Until [#1889](https://github.com/pgdogdev/pgdog/issues/1889) is fixed, use one of these:

- Disable server-side cursors, which is what Django [recommends](https://docs.djangoproject.com/en/stable/ref/databases/#transaction-pooling-server-side-cursors) for transaction poolers:

    ```python
    DATABASES = {
        "default": {
            # ...
            "DISABLE_SERVER_SIDE_CURSORS": True,
        }
    }
    ```

- Wrap the loop in `transaction.atomic()`. The cursor is then not declared `WITH HOLD`, and PgDog keeps the client on one server connection until the transaction ends.
- Use a separate user in [session mode](features/connection-pooler/session-mode.md) for the code that calls `iterator()`.

All three are tested in [`integration/python/test_django.py`](https://github.com/pgdogdev/pgdog/blob/main/integration/python/test_django.py).

### JDBC

The Java PostgreSQL driver (JDBC) is using prepared statements to execute _all_ commands, including `BEGIN`, `SET`, and simple queries that don't include parameters (e.g., `$1`, `$2`, etc.)

This is usually fine; however, if you're using [manual routing](features/load-balancer/manual-routing.md), the comment can be cached client-side and cause incorrect query routing. To avoid this, enable the `extendedForPrepared` setting:

```java
String url = "jdbc:postgresql://localhost:6432/pgdog?preferQueryMode=extendedForPrepared";
Connection conn = DriverManager.getConnection(url, "user", "password");
```

### psycopg2

`psycopg2` doesn't support prepared statements. It will use the simple protocol and inject parameters directly into the query string client-side.

This doesn't cause any query routing issues; however, PgDog can't effectively cache the query syntax tree and has to parse queries _every time_ they are executed. This is computationally expensive. Consider switching to `psycopg` (version 3).

### Prisma

Prisma doesn't correctly use the `IN` clause with arrays, causing it to generate a very large number of unique prepared statements. This is not a big problem, but if left unchecked, can cause heavy memory usage in PgDog. Consider setting a lower prepared statements [cache limit](features/connection-pooler/prepared-statements.md#cache-limit):

=== "pgdog.toml"

    ```toml
    [general]
    prepared_statements_limit = 1_000
    ```

=== "Helm chart"

    ```yaml
    preparedStatementsLimit: 1_000
    ```
