---
icon: material/filter-cog
---

# General settings

General settings are relevant to the operations of the pooler itself, or apply to all database pools.

### `host`

The IP address of the local network interface PgDog will bind to listen for connections.

!!! note "Requires restart"

    This setting cannot be changed at runtime.

Default: **`0.0.0.0`** (all interfaces)

### `port`

The TCP port PgDog will bind to listen for connections.

Default: **`6432`**

!!! note "Requires restart"

    This setting cannot be changed at runtime.

### `listen_backlog`

Maximum number of pending client connections waiting to be accepted on the TCP socket. Increase this to accommodate many clients reconnecting at once. On Linux, the effective value is capped by `net.core.somaxconn`, so increase that limit as well.

!!! note "Requires restart"

    This setting cannot be changed at runtime.

Default: **`1_024`**

### `workers`

Number of Tokio threads to spawn at pooler startup. In multi-core systems, the recommended setting is two (2) per
virtual CPU. The value `0` means to spawn no threads and use the current thread runtime (single-threaded). This option is better on IO-bound systems where multi-threading is not necessary and could even hamper performance.

Default: **`2`**

!!! note "Requires restart"

    This setting cannot be changed at runtime.

### `background_workers`

Maximum number of background threads used to offload blocking or CPU-intensive tasks, like SCRAM authentication. Set to `0` (default) to run this on the runtime workers instead.

!!! note "Requires restart"

    The background thread limit is set at startup.

Default: **`0`** (offloading disabled)

### `default_pool_size`

Default maximum number of server connections per database pool. The pooler will not open more than this many PostgreSQL database connections when serving clients.

`max_pool_size` is an alias for this setting.

!!! note "Recommendation"

    It's recommended to keep this value below the supported connections of the backend database(s) to allow connections for maintenance in high load scenarios.

Default: **`10`**

### `min_pool_size`

Default minimum number of connections per database pool to keep open at all times. Keeping some connections
open minimizes cold start time when clients connect to the pooler for the first time.

Default: **`1`**

### `pooler_mode`

Default pooler mode to use for database pools.

Available options:

- `session`
- `transaction` (default)
- `statement`

See [transaction mode](../../features/connection-pooler/transaction-mode.md) and [session mode](../../features/connection-pooler/session-mode.md) for more details on each mode.

Default: **`transaction`**

## TLS

### `tls_certificate`

Path to the TLS certificate PgDog will use to setup TLS connections with clients. If none is provided, TLS will be disabled.

Default: **none**

### `tls_private_key`

Path to the TLS private key PgDog will use to setup TLS connections with clients. If none is provided, TLS will be disabled.

Default: **none**

### `tls_client_required`

Reject clients that connect without TLS. Consider setting this to `true` when using the `enabled_plain` mode of [`passthrough_auth`](#passthrough_auth).

Default: **`false`** (disabled)

### `tls_client_ca_certificate`

Path to the CA bundle PgDog uses to validate certificates presented by TLS clients. With a client CA configured, a password-authenticated user needs a certificate by default. Set `tls_client_certificate_required = false` for that user in `users.toml` to allow password-only login over TLS. To require TLS for all clients, set [`tls_client_required`](#tls_client_required).

Default: **none**

### `tls_verify`

How to handle TLS connections to Postgres servers. By default, PgDog will attempt to establish TLS and will accept _any_ server certificate.

Default: **`prefer`**

Available options are:

- `disabled` (disable TLS)
- `prefer` (no certificate validation)
- `verify_ca` (validate certificate only)
- `verify_full` (validate certificate _and_ matching hostname)

### `tls_server_ca_certificate`

Path to a certificate bundle used to validate the server certificate on TLS connection creation. Used in conjunction with `verify_ca` or `verify_full` in [`tls_verify`](#tls_verify).

Default: **none**

### `tls_server_certificate`

Path to the PEM client certificate PgDog presents when connecting to PostgreSQL servers that require mutual TLS (mTLS). Set [`tls_server_private_key`](#tls_server_private_key) as well.

Individual `[[databases]]` entries can override the certificate and private key.

Default: **none** (no client certificate presented to PostgreSQL)

### `tls_server_private_key`

Path to the PEM private key for [`tls_server_certificate`](#tls_server_certificate). Both this and `tls_server_certificate` settings must be provided together.

Default: **none**

## Healthchecks

### `healthcheck_interval`

Frequency of healthchecks performed by PgDog to ensure connections provided to clients from the pool are working.

Default: **`30_000`** (30s)

### `idle_healthcheck_interval`

Interval in milliseconds between healthchecks on idle connections. Set to `0` to disable idle healthchecks.

Default: **`30_000`** (30s)

#### Note on `min_pool_size`

[Healthchecks](../../features/load-balancer/healthchecks.md) try to use existing idle connections to validate the database is up and running. If there are no idle connections available, PgDog will create an ephemeral connection to perform the healthcheck. If you want to avoid this, make sure to set `min_pool_size` to at least `1`.

### `idle_healthcheck_delay`

Delay running idle healthchecks at PgDog startup to give databases (and pools) time to spin up.

Default: **`5_000`** (5s)

### `healthcheck_timeout`

Maximum amount of time to wait for a healthcheck query to complete.

Default: **`5_000`** (5s)

### `require_healthcheck_on_discovery`

Require newly added load balancer targets to pass a healthcheck before they can serve queries. This prevents traffic from reaching a newly discovered server before PgDog has checked its health.

This setting should be enabled when using the [autodiscovery](../../enterprise_edition/autodiscovery.md) feature.

Default: **`false`** (disabled)

### `connection_recovery`

Controls if server connections are recovered or dropped if a client abruptly disconnects.

Available options:

- `recover` (default)
- `rollback_only`
- `drop`

`rollback_only` will only attempt to `ROLLBACK` any unfinished transactions but won't attempt to resynchronize connections. `drop` will close connections, without attempting recovery.

### `client_connection_recovery`

Controls whether to disconnect clients upon encountering connection pool errors (e.g., checkout timeout). Set this to `drop` if your clients are async / use pipelining mode.

Available options:

- `recover` keeps the client connected after a checkout timeout
- `drop` (default)

## Timeouts

These settings control how long PgDog waits for maintenance tasks to complete. These timeouts make sure PgDog can recover
from abnormal conditions like hardware failure.

### `rollback_timeout`

How long to allow for `ROLLBACK` queries to run on server connections with unfinished transactions. See [transaction mode](../../features/connection-pooler/transaction-mode.md) for more details.

Default: **`5_000`** (5s)

### `ban_timeout`

Connection pools blocked from serving traffic due to an error will be placed back into active rotation after this long. This ensures
that servers don't stay blocked forever due to healthcheck false positives.

Default: **`300_000`** (5 minutes)

### `ban_replica_lag`

Ban a replica from serving read queries if its replication lag (in milliseconds) exceeds this threshold. See [replication failover](../../features/load-balancer/replication-failover.md).

Default: **disabled** (no time-based lag ban)

### `ban_replica_lag_bytes`

Ban a replica from serving read queries if its replication lag (in bytes) exceeds this threshold.

Default: **disabled** (no byte-based lag ban)

### `shutdown_timeout`

How long to wait for active clients to finish transactions when shutting down. This ensures that PgDog redeployments disrupt as few
queries as possible.

Default: **`60_000`** (60s)

### `shutdown_termination_timeout`

How long to wait for active connections to be forcibly terminated after `shutdown_timeout` expires. If set, PgDog will send `CANCEL` requests to PostgreSQL for any remaining active queries before tearing down connection pools. This prevents long-running queries from lingering after shutdown begins.

Default: **disabled**

### `query_timeout`

Maximum amount of time to wait for a Postgres query to finish executing. Use only in unreliable network conditions or when Postgres runs on unreliable hardware.

Default: **disabled**

### `query_cancellation_timeout`

Maximum time, in milliseconds, for PgDog to open a connection to Postgres, send a query cancellation request, and wait for Postgres to acknowledge the request by closing that connection.

Default: **`5_000`** (5s)

### `connect_timeout`

Maximum amount of time to allow for PgDog to create a connection to Postgres.

Default: **`5_000`** (5s)

### `connect_attempts`

Maximum number of attempts to open a PostgreSQL connection. With the default of `1`, PgDog will return a connection error to the client without retrying and ban the pool from serving read queries.

Default: **`1`**

### `connect_attempt_delay`

Amount of time to wait between connection attempt retries.

Default: **`0`** (0ms)

### `checkout_timeout`

Maximum amount of time a client is allowed to wait for a connection from the pool.

Default: **`5_000`** (5s)

### `idle_timeout`

Close server connections that have been idle, i.e., haven't served a single client transaction, for this amount of time.

Default: **`60_000`** (60s)

### `client_idle_timeout`

Close client connections that have been idle, i.e., haven't sent any queries, for this amount of time.

Default: **disabled**

### `client_idle_in_transaction_timeout`

Close client connections that have been idle inside a transaction for this amount of time. This prevents clients from holding server connections indefinitely while in a transaction.

Default: **disabled**

### `client_login_timeout`

Maximum amount of time new clients have to complete authentication. Clients that don't will be disconnected.

Default: **`60_000`** (60s)

### `server_lifetime`

Maximum amount of time a server connection is allowed to exist. Any connections exceeding this limit will be closed once they are checked back into the pool.

Default: **`86400000`** (24h)

### `server_lifetime_jitter`

Maximum random adjustment applied to `server_lifetime` per backend connection. Each connection's effective lifetime is sampled uniformly from `[server_lifetime - jitter, server_lifetime + jitter]` once at creation, breaking up synchronized retirement of connection cohorts that opened together (e.g. during a traffic ramp).

Default: **`0`** (no jitter)

## Load balancer

### `load_balancing_strategy`

Which strategy to use for load balancing read queries. See [load balancer](../../features/load-balancer/index.md) for more details. Available options are:

- `random`
- `least_active_connections`
- `round_robin`
- `weighted_round_robin` distributes reads in proportion to each server's [`lb_weight`](databases.md#lb_weight).

Default: **`random`**

### `read_write_strategy`

How aggressive the query parser should be in determining read vs. write queries.

Available options:

- `conservative` (default): transactions are writes, standalone `SELECT` are reads
- `aggressive`: use first statement inside a transaction for determining query route

Default: **`conservative`**

### `read_write_split`

How to handle the separation of read and write queries.

Available options:

- `include_primary`
- `exclude_primary`
- `include_primary_if_replica_banned`
- `prefer_primary`
- `include_primary_if_replica_lag` (deprecated). Use `lsn_fallback` in `[load_balancer]` to choose what happens when no replica has reached a read's requested LSN.

`include_primary` uses the primary database as well as the replicas to serve read queries. `exclude_primary` will send all read queries to replicas, leaving the primary to serve only writes.

`include_primary_if_replica_banned` strategy will only send reads to the primary if one or more replicas have been banned. This is useful in case you want to use the primary as a failover for reads.

`prefer_primary` routes queries to the primary unless the client requests a replica with the `pgdog.role` session parameter or a `/* pgdog_role: replica */` comment.

Default: **`include_primary`**

### `healthcheck_port`

Enable load balancer [HTTP health checks](../../features/load-balancer/healthchecks.md#load-balancer-health-check) with the HTTP server running on this port.

Default: **none** (disabled)

## Monitoring

### `openmetrics_host`

IP address of the local interface on which the OpenMetrics HTTP endpoint listens. The endpoint is enabled by setting [`openmetrics_port`](#openmetrics_port).

!!! note "Requires restart"

    This setting cannot be changed at runtime.

Default: **`0.0.0.0`** (all interfaces)

### `openmetrics_port`

The port used for the OpenMetrics HTTP endpoint.

Default: **none** (disabled)

### `openmetrics_namespace`

Prefix added to all metric names exposed via the OpenMetrics endpoint.

Default: **none**

## Authentication

### `auth_type`

What kind of [authentication](../../features/auth/index.md) mechanism to use for client connections.

Currently supported:

- `scram` (SCRAM-SHA-256)
- `md5` (MD5)
- `trust`
- `plain` (the client sends its password in cleartext)
- `external_token` (the client supplies a token that PgDog validates against the database)

Default: **`scram`**

`md5` is very quick but not secure, while `scram` authentication is slow but has better security features. If security isn't a concern but latency for connection creation is, consider using `md5`. To disable auth and allow passwordless connections, use `trust`.

### `passthrough_auth`

Toggle automatic creation of connection pools given the user name, database and password. See [passthrough authentication](../../features/auth/password.md#passthrough-authentication).

Available options are:

- `disabled` turns off passthrough authentication
- `enabled` enables passthrough when PgDog has a TLS certificate and private key configured
- `enabled_plain` enables passthrough even without a TLS configuration
- `enabled_allow_change` works like `enabled` and lets clients update the pool's password after it changes in PostgreSQL
- `enabled_plain_allow_change` works like `enabled_plain` and allows the same password updates. See [changing passwords](../../features/auth/password.md#changing-passwords)

Passthrough auth requests the password in plaintext. Set [`tls_client_required`](#tls_client_required) to require encryption for client connections.

Default: **`disabled`**

### `passthrough_auth_debounce_delay`

How long, in milliseconds, to reuse a passthrough authentication check result for the same credentials.

Default: **`1_000`** (1s)

### `auth_token_cache_size`

Maximum number of entries in the client token passthrough authentication cache.

Default: **`1_000`**

## Prepared statements

### `prepared_statements`

Controls which prepared statement protocols PgDog rewrites for its global cache.

| Setting              | Extended named | Extended anonymous | Simple `PREPARE`/`EXECUTE` | Notes                                                                                                                     |
| -------------------- | -------------- | ------------------ | -------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `disabled`           | no             | no                 | no                         | Statements are forwarded as-is with no rewriting.                                                                         |
| `extended`           | yes            | no                 | no                         | Default. Rewrites named extended-protocol statements (`Parse`/`Bind`/`Execute`).                                          |
| `extended_anonymous` | yes            | yes                | no                         | Also rewrites unnamed (anonymous) extended-protocol statements.                                                           |
| `full`               | yes            | no                 | yes                        | Superset of `extended`. Also rewrites simple-protocol `PREPARE`/`EXECUTE`. Requires parsing every query; higher CPU cost. |

Default: **`extended`**

### `prepared_statements_limit`

Number of prepared statements that will be allowed for each server connection. If this limit is reached, the least used statement is closed
and replaced with the newest one. Additionally, any unused statements in the [global cache](../../features/connection-pooler/prepared-statements.md) above this
limit will be removed.

Default: **`5_000`**

### `prepared_statements_ttl`

Maximum time, in milliseconds, a prepared statement may remain prepared on a server connection.

Expired statements are closed and prepared again when used, allowing PostgreSQL to replace stale execution plans.

Omit this setting or set it to `0` to disable expiration.

Expiration times are spread out by [`prepared_statements_ttl_jitter`](#prepared_statements_ttl_jitter).

Default: **none** (disabled)

### `prepared_statements_ttl_jitter`

Maximum random adjustment, in milliseconds, to [`prepared_statements_ttl`](#prepared_statements_ttl).

Each statement receives an expiration time between `ttl - jitter` and `ttl + jitter` when it is prepared.

The effective jitter is capped at `ttl - 1` millisecond. Set to `0` to disable jitter. This setting has no effect when statement expiration is disabled.

Default: **`30_000`** (30 seconds)

## Pub/sub

### `pub_sub_channel_size`

Enables support for [pub/sub](../../features/connection-pooler/pub_sub.md) and configures the size of the background task queue.

Default: **`0`** (disabled)

## Mirroring

### `mirror_queue`

How many transactions can wait while the mirror database processes previous requests. Increase this to lose less traffic while replaying, in case the mirror database is slower than production.

Default: **`128`**

### `mirror_exposure`

How many transactions to send to the mirror as a fraction of regular traffic. Acceptable value is a floating point number between 0.0 (0%) and 1.0 (100%).

Default: **`1.0`**

## Sharding

### `dry_run`

Enable the query parser in single-shard deployments and record its decisions. Can be used to test compatibility with a future sharded deployment in production. Routing decisions are available in the query cache, visible by running `SHOW QUERY_CACHE` in the [admin](../../administration/index.md) database. See [dry run mode](../../features/sharding/dry-run.md) for more details.

Default: **`false`** (disabled)

### `cross_shard_disabled`

Disable cross-shard queries globally. When enabled, queries touching more than one shard are rejected.

Default: **`false`** (cross-shard queries allowed)

### `expanded_explain`

When enabled, PgDog appends its own routing annotations to `EXPLAIN` output, showing how the query was routed (e.g., which sharding key matched, which parameter supplied the value, or whether the query was broadcast to all shards).

Default: **`false`** (disabled)

### `two_phase_commit`

Enable [two-phase commit](../../features/sharding/2pc/index.md) for write, cross-shard transactions.

Default: **`false`** (disabled)

### `two_phase_commit_auto`

Automatically use two-phase commit for single-statement writes that span shards. Requires [`two_phase_commit`](#two_phase_commit).

Default: **`false`** (disabled)

### `two_phase_commit_wal_dir`

Directory where the [two-phase commit](../../features/sharding/2pc/index.md) write-ahead log is stored.

!!! note "Requires restart"

    This setting cannot be changed at runtime.

Default: **none** (two-phase commit runs without WAL crash recovery)

### `two_phase_commit_wal_segment_size`

Maximum size, in bytes, of a single 2pc WAL segment file before it is rotated.

Default: **`16_777_216`** (16 MiB)

### `two_phase_commit_wal_fsync_interval`

How long, in milliseconds, the 2pc WAL writer waits to coalesce concurrent appends into a single fsync. Setting this to `0` disables waiting for additional appends; records already queued in the channel when the writer wakes are still batched into one fsync. Higher values trade per-transaction commit latency for fewer fsyncs under load.

Default: **`0`**

### `two_phase_commit_wal_checkpoint_interval`

How often, in milliseconds, to write a checkpoint record to the 2pc WAL and garbage-collect old segments.

Default: **`15_000`** (15s)

### `query_cache_limit`

Limit on the number of statements saved in the statement cache used to accelerate query parsing. The saved statements are visible by running the `SHOW QUERY_CACHE` in the [admin database](../../administration/index.md).

Default: **`1_000`**

### `query_parser_enabled`

!!! warning "Deprecated setting"

    This setting is deprecated. Use [`query_parser`](#query_parser) instead.

Force-enable query parsing to take advantage of its features in non-sharded databases, like [advisory locks](../../features/connection-pooler/transaction-mode.md#advisory-locks) or managing [session state](../../features/connection-pooler/transaction-mode.md#session-state).

Default: **`false`**

### `query_parser`

Toggle the query parser to enable/disable query parsing and all of its benefits. By default, the query parser is turned on automatically, so only disable it if you know what you're doing.

Available options:

- `on` (enabled)
- `off` (disabled)
- `auto` (automatically enabled or disabled, depending on database configuration)
- `session_control` parses session and transaction control statements such as `SET`, `BEGIN`, and `COMMIT`
- `session_control_and_locks` also parses PostgreSQL advisory lock calls

Default: **`auto`**

### `regex_parser_limit`

Maximum number of bytes from the start of a query that the regex pre-parser inspects for session control statements and advisory lock calls.

Default: **`1_000`**

### `system_catalogs`

Controls how PgDog routes queries on system catalog tables such as `pg_database` and `pg_class`. By default, PgDog treats the catalogs as identical on all shards and routes catalog reads from a given client connection to the same shard.

Available options:

- `omnisharded`
- `omnisharded_sticky` (default)
- `sharded`

Default: **`omnisharded_sticky`** (enabled)

### `omnisharded_sticky`

If turned on, queries touching [omnisharded](../../features/sharding/omnishards.md) tables are always sent to the same shard for any given client connection. The shard is determined at random on connection creation.

Default: **`false`**

### `sharding_lookup_cache_size`

Maximum size, in bytes, of the sharding key lookup cache per database cluster. The cache stores results of `lookup_query` configured in `[[sharded_tables]]`.

When the cache fills, the least recently used entries are evicted. Configuration reloads clear the cache.

Default: **`67_108_864`** (64 MiB)

### `sharding_lookup_timeout`

Maximum time, in milliseconds, a sharding key `lookup_query` may run. If it times out, the statement waiting for that lookup fails.

Default: **`5_000`** (5 seconds)

### `resharding_copy_format`

Which format to use for `COPY` statements during [resharding](../../features/sharding/resharding/index.md).

Available options:

- `binary` (default)
- `text`

`text` format is required when migrating from `INTEGER` to `BIGINT` primary keys during resharding.

### `resharding_parallel_copies`

How many parallel `COPY` workers to launch during [resharding](../../features/sharding/resharding/index.md), irrespective of the number of available replicas.

Default: **`1`**

### `resharding_parallel_within_table_copies`

Number of parallel source reads for each table copy during resharding. Increasing this can speed up copies of TOAST-heavy tables.

Default: **`1`**

### `resharding_copy_retry_max_attempts`

Maximum number of retries for a failed table copy during resharding (per-table). Retries use exponential backoff starting at [`resharding_copy_retry_min_delay`](#resharding_copy_retry_min_delay), doubling each attempt and capped at 32×.

Default: **`5`**

### `resharding_copy_retry_min_delay`

Base delay, in milliseconds, between table copy retries during resharding. Each successive attempt doubles the delay, capped at 32×.

Default: **`1_000`** (1s)

### `resharding_replication_retry_max_attempts`

Maximum number of retries for a transient error during the logical replication streaming phase of resharding. `0` means retry indefinitely.

Default: **`5`**

### `resharding_replication_retry_min_delay`

Fixed delay, in milliseconds, between replication stream retry attempts. Unlike [`resharding_copy_retry_min_delay`](#resharding_copy_retry_min_delay), this value is not subject to exponential backoff; the same delay is applied on every attempt.

Default: **`1_000`** (1s)

### `reload_schema_on_ddl`

!!! warning

    This setting requires [PgDog Enterprise Edition](../../enterprise_edition/index.md) to work as expected. If using the open source edition,
    it will only work with single-node PgDog deployments, e.g., in local development or CI.

Automatically reload the schema cache used by PgDog to route queries upon detecting DDL statements (e.g., `CREATE TABLE`, `ALTER TABLE`, etc.).

Default: **`true`** (enabled)

### `load_schema`

Controls whether PgDog loads the database schema at startup for query routing.

Available options:

- `on`: always load schema on startup
- `off`: disable loading schema
- `auto` (default) loads the schema when the database is sharded

Default: **`auto`**

### `canonicalize_type_information`

Controls whether PgDog attempts to maintain a canonical set of identifiers for
custom types. Types that are not built-in to PostgreSQL have a unique identifier
(OID) assigned upon creation. The same type may end up having different OIDs
across shards.

If this setting is enabled, any queries that reference the `pg_type` table or
cast to `regtype` will be routed to shard 0. PgDog will then map any OIDs
to/from that canonical set when messages are sent to individual shards.

This setting is disabled by default. It is recommended that it be enabled for
users who are using sharding, and use any types from extensions or types created
with `CREATE TYPE`.

Default: **`false`** (disabled)

### `cutover_traffic_stop_threshold`

Replication lag threshold (in bytes) at which PgDog will pause traffic automatically during a [traffic cutover](../../features/sharding/resharding/cutover.md#pause-queries).

Default: **`1_000_000`** (1 MB)

### `cutover_replication_lag_threshold`

Replication lag (in bytes) that must be reached before PgDog will [swap the configuration](../../features/sharding/resharding/cutover.md#swap-the-configuration) during a cutover.

Default: **`0`** (0 bytes)

### `cutover_last_transaction_delay`

Time (in milliseconds) since the last transaction on any table in the publication before PgDog will [swap the configuration](../../features/sharding/resharding/cutover.md#swap-the-configuration) during a cutover.

Default: **`1_000`** (1s)

### `cutover_timeout`

Maximum amount of time (in milliseconds) to wait for the [cutover thresholds](../../features/sharding/resharding/cutover.md#thresholds) to be met. If exceeded, PgDog will take the action specified by [`cutover_timeout_action`](#cutover_timeout_action).

Default: **`30_000`** (30s)

### `cutover_timeout_action`

Action to take when [`cutover_timeout`](#cutover_timeout) is exceeded.

Available options:

- `abort` (default): abort the cutover and resume traffic on the source database
- `cutover`: proceed with the cutover to the destination database

Default: **`abort`**

## Logging

### `log_format`

Format to use for PgDog application logs.

Available options:

- `text` (default): human-readable text logs
- `json`: structured JSON logs suitable for ECS/Datadog ingestion (`{"timestamp":"2026-05-19T10:40:00.330523Z","level":"INFO","fields":{"message":"body", "field": "value"}}`)
- `json_flattened`: structured JSON logs with flattened fields at the top level (`{"timestamp":"2026-05-19T11:24:44.192447Z","level":"INFO","message":"body","field":"value"}`)

Default: **`text`**

### `log_level`

Log filter directives using the same syntax as the `RUST_LOG` environment variable (e.g. `info`, `debug`, `pgdog=debug,hyper=warn`).

Default: **`info`**

### `log_connections`

If enabled, log every time a user creates a new connection to PgDog.

Default: **`true`** (enabled)

### `log_disconnections`

If enabled, log every time a user disconnects from PgDog.

Default: **`true`** (enabled)

### `log_dedup_window`

Window, in milliseconds, over which to deduplicate identical log messages. Identical messages (same level, target, and body) that exceed [`log_dedup_threshold`](#log_dedup_threshold) within this window are suppressed and replaced with a single summary line at the end of the window. Set to `0` to disable throttling.

Default: **`0`** (disabled)

### `log_dedup_threshold`

Number of identical log messages allowed within [`log_dedup_window`](#log_dedup_window) before further duplicates are suppressed. Set to `0` to disable throttling.

Default: **`0`** (disabled)

### `query_log`

Path to a file where all queries are logged. Logging every query is slow; avoid using this in production.

Default: **none** (disabled)

### `query_log_stdout`

Log client SQL at `INFO` level. Query text is limited by [`log_query_sample_length`](#log_query_sample_length), and control characters are sanitized to keep each entry on one line.

Default: **`false`** (disabled)

### `log_min_duration_parse`

Minimum query parsing duration, in milliseconds, that triggers a `WARN` log with a sample of the query text.

This measures PgDog SQL parser speed, not PostgreSQL execution time.

A value of `0` logs every query parser event.

Default: **none** (disabled)

### `log_query_sample_length`

Maximum number of query-text characters included in query log samples, including slow-parse and oversized-query messages.

Default: **`1_000`** characters

### `query_size_limit`

Maximum size, in bytes, of a query PgDog will accept and serve. When a message exceeds this size, the action taken depends on [`query_size_limit_action`](#query_size_limit_action).

!!! note

    This setting is useful for protecting the query parser from very large SQL texts that could cause excessive CPU or memory usage.

Default: **none** (disabled)

### `query_size_limit_action`

Action to take when a client query message exceeds [`query_size_limit`](#query_size_limit).

Available options:

- `warn` (default): log a warning with a sample of the query; the query is still executed normally
- `block`: reject the message before reading it into memory, send the client a FATAL error (`54000`), and disconnect

Default: **`warn`**

## Statistics

### `stats_period`

How often to calculate averages shown in `SHOW STATS` [admin](../../administration/index.md) command and the [Prometheus](../../features/metrics.md) metrics.

Default: **`15_000`** (15s)

## DNS

### `dns_ttl`

Overrides the TTL set on DNS records received from DNS servers. Allows for faster failover when the primary/replica hostnames are changed by the database hosting provider.

Default: **none** (disabled)

## Replication

### `lsn_check_delay`

For how long to delay checking for [replication delay](../../features/load-balancer/replication-failover.md).

Default: **disabled**

### `lsn_check_interval`

How frequently to run the [replication delay](../../features/load-balancer/replication-failover.md) check.

Default: **`5_000`** (5s)

### `lsn_check_timeout`

Maximum amount of time allowed for the [replication delay](../../features/load-balancer/replication-failover.md) query to return a result.

Default: **`5_000`** (5s)

## Unique IDs

### `unique_id_function`

Function used by PgDog to generate unique IDs.

Available options:

- `standard` (default): 64-bit function using the entire 64-bit range
- `compact`: 53-bit function whose output fits in a JavaScript-safe integer

Default: **`standard`**

### `unique_id_min`

Minimum value returned by the unique ID generator. Useful for reserving a range of low IDs for fixtures or system rows.

Default: **`0`**
