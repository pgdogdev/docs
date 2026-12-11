---
icon: material/clipboard-text-search-outline
---

# Audits

!!! note "New and experimental"

    This feature is new, experimental and somewhat incomplete. Please make sure to test it before deploying to production.

Audits allow you to record and later inspect all queries executed through PgDog by all clients. This allows security teams to inspect database access logs and detect irregular data access patterns going back weeks and even months.

PgDog's auditing implementation differs somewhat from `pg_audit` (and similar extensions) because it runs inside the proxy and not the database. This allows operators to horizontally scale the auditing process, without the database doing the heavy lifting of writing all queries to a single file (e.g., its log file).

## Getting started

Audits are **disabled** by default. To enable them, set the following in [`pgdog.toml`](../../configuration/pgdog.toml/general.md):

=== "pgdog.toml"

    ```toml
    [audits]
    enabled = true
    ```

=== "Helm chart"

    ```yaml
    audits:
      enabled: true
    ```

When audits are enabled, every statement executed through PgDog will be logged to a local file (called `audits.ndjson`), with automatic rotation of that file when it gets too large.

The following information is logged for each query execution:

| Field        | Description                                                          |
| ------------ | -------------------------------------------------------------------- |
| `timestamp`  | Timestamp (in UTC) when the query was executed.                      |
| `query`      | The query SQL text.                                                  |
| `parameters` | List of statement parameter values if the extended protocol is used. |
| `user`       | The name of the user (in `users.toml`) that executed the query.      |
| `database`   | The database the user is connected to (from `pgdog.toml`).           |
| `duration`   | How long (in ms) the query took to finish executing.                 |
| `rows`       | The number of rows returned, updated or inserted by the statement.   |

The audit records are saved in JSON format, delimited by a newline.

### Configuration

Audits are configurable and support the following settings:

| Setting        | Description                                                                                                                                                                                                           |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `enabled`      | Enable/disable auditing queries. This setting can be changed without restarting PgDog.                                                                                                                                |
| `path`         | Local directory (absolute or relative to `$PWD`) where the audit logs are stored.                                                                                                                                     |
| `rotate_bytes` | When the audit file reaches this many bytes, PgDog will flush its contents to disk and archive it in the directory configured by `path`. The name of the file will include a timestamp of when that file was written. |
| `queue_size`   | Maximum number of audit records (query executions) that can be written at the same time.                                                                                                                              |
| `backend`      | Where the audit logs are being written. Currently, only local files are supported.                                                                                                                                    |

##### Example

=== "pgdog.toml"

    ```toml
    [audits]
    enabled = true
    rotate_bytes = 1_048_576 # 1 MB
    path = "/var/lib/pgdog/audits"
    queue_size = 1024
    backend = "file"
    ```

=== "Helm chart"

    ```yaml
    audits:
      enabled: true
      rotateBytes: 1048576
      queueSize: 1024
      backend: file
    ```

## Limitations

Audits are a new feature and aren't fully finished, and the following limitations currently apply.

### Client drivers & encoding

PgDog audits can currently only decode extended protocol parameters encoded using the text format. Drivers like `asyncpg`, which use binary format, currently are not supported. Statements sent with those drivers will show the query text, but not their parameter values.

### Best effort

Audit records are saved asynchronously, and queries do not wait on them before executing on the database.

If a query audit record is not recorded on disk, e.g., because the disk ran out of space or failed to save the file, the record is discarded, and the query is allowed to execute anyway.

This is currently not configurable, and systems that require strong auditing guarantees should consider alternatives.

## Performance

Since audit records are saved asynchronously, PgDog auditing is quite fast and has minimal impact on query execution.
