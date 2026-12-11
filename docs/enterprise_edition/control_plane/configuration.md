---
icon: material/filter-cog
---

# Configuration

Just like PgDog, the control plane is configured using a TOML configuration file. By default, the config is loaded from a file called `control.toml`, located in the current working directory (`$PWD`).

Alternatively, you can set the `CONTROL_CONFIG` environment variable with the absolute or relative path to the configuration file.

## Example

The control plane comes with its own [Helm chart](installation.md#kubernetes). All configuration is documented with both the TOML and chart examples, and follows a similar hierarchy, e.g.:

=== "control.toml"

    ```toml title="control.toml"
    workers = 4

    [kube]
    namespaces = ["pgdog"]
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        workers: 4
        kube:
          namespaces: [pgdog]
    ```

## General settings

### `host`

Address of the network interface used for incoming HTTP connections. Used both by the [web dashboard](index.md) and PgDog processes to communicate with the control plane.

Default: **`0.0.0.0`** (all IPv4 interfaces)

### `port`

TCP port for HTTP connections.

Default: **`8080`**

### `workers`

Number of HTTP worker threads. Set this to the number of available vCPUs.

Default: **`2`**

### `environment`

Deployment environment. Available values:

- `production`
- `staging`

This is used for differentiating between production and non-production deployments of the control plane. The non-production deployments will show a banner in the web dashboard.

Default: **`production`**

## Network security

The following settings protect the control plane PgDog API from unauthorized access.

### `enabled`

Enable/disable IP filtering for the PgDog API.

Default: **`false`** (disabled)

### `allowed_cidrs`

List of IPs and CIDR ranges allowed to communicate with the control plane using the PgDog API.

Default:

- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`
- `127.0.0.0/8`
- `::1/128`
- `fc00::/7`

If `enabled` is set to true, together with this default, all public Internet traffic to the control plane will be restricted.

### Example

=== "control.toml"

    ```toml title="control.toml"
    [api.pgdog.ip_allowlist]
    enabled = true
    allowed_cidrs = ["10.42.0.0/16", "192.0.2.15/32"]
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        api:
          pgdog:
            ip_allowlist:
              enabled: true
              allowed_cidrs:
                - "10.42.0.0/16"
                - "192.0.2.15/32"
    ```

## Authentication

### `tokens`

List of bearer tokens allowed to use the PgDog API. When configured, PgDog processes won't be able to connect to the control plane unless their [token](../../configuration/pgdog.toml/control.md#token) matches this list.

Default: **`none`** (disabled)

### `cookie_secret`

Actix Web session encryption key used for authenticating web requests to the control plane. If not configured, the control plane will generate a random one at startup, invalidating all existing sessions.

If configured, make sure it's at least 32 bytes. It can also be set via the `COOKIE_SECRET` environment variable.

Default: **random**

### `cookie_secure`

Set the `Secure` flag on session and CSRF cookies, which will make the control plane serve the cookies over HTTPS connections only.

Default: **`true`**

### `session_max_age_days`

Maximum control plane web dashboard session duration, in days.

Default: **`30`** (30 days)

## Web tokens

Browser authentication with static tokens to control access to the web dashboard. This can replace [OAuth](#oauth) authentication.

### `tokens` { #web_token_tokens }

List of tokens that can be used to authenticate to the web dashboard.

Default: **`[]`** (disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [auth.web_token]
    tokens = ["super-secret-password"]
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        auth:
          web_token:
            tokens: ["super-secret-password"]
    ```

## OAuth

### `redirect_base_url`

The base URL used for OAuth HTTP redirects. This should be set to the reachable address of the control plane and must match authorized origins of the OAuth provider, e.g., https://pgdog.acme.com.

Default: **`http://localhost:8080`**

### `state_max_age_min`

Maximum duration of the OAuth cookie, in minutes. The user must finish the login within this period or the cookie expires and the user has to re-authenticate via GitHub/Google.

Default: **`10`** (10 minutes)

## GitHub auth

### `client_id` { #github_client_id }

GitHub OAuth client ID. Can also be configured via the `GITHUB_CLIENT_ID` environment variable.

Default: **none** (required if using GitHub auth)

### `client_secret` { #github_client_secret }

GitHub OAuth client secret. Can also be configured via the `GITHUB_CLIENT_SECRET` environment variable.

Default: **none** (required if using GitHub auth)

### `allowed_orgs`

List of GitHub organizations allowed to authenticate to the control plane. When configured, only users that belong to these organizations will be allowed to authenticate.

!!! warning "Allowed orgs"

    If no allowed orgs are configured, GitHub authentication will be disabled. Make sure to configure at least one organization before deploying to production.

Default: **`empty`** (no restrictions)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [auth]
    redirect_base_url = "https://pgdog.acme.com"

    [auth.github]
    client_id = "your-github-client-id"
    # Set GITHUB_CLIENT_SECRET in the control plane environment.
    allowed_orgs = ["acme-corp"]
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        auth:
          redirect_base_url: https://pgdog.acme.com
          github:
            client_id: your-github-client-id
            allowed_orgs: [acme-corp]
            secret:
              name: pgdog-oauth-secrets
              clientSecretKey: github-client-secret
    ```

## Google auth

### `client_id` { #google_client_id }

Google OAuth client ID. Can also be configured via the `GOOGLE_CLIENT_ID` environment variable.

Default: **none** (required if using Google auth)

### `client_secret` { #google_client_secret }

Google OAuth client secret. Can also be configured via the `GOOGLE_CLIENT_SECRET` environment variable.

Default: **none** (required if using Google auth)

### `allowed_domains`

Google Workspace domains allowed to authenticate to the control plane. Both the user's verified email domain and their Workspace domain must be in this list.

!!! warning "Allowed users"

    Configure at least one domain to enable Google sign-in. If none are configured, Google auth will be disabled.

Default: **`empty`** (Google auth disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [auth]
    redirect_base_url = "https://pgdog.acme.com"

    [auth.google]
    client_id = "your-client-id.apps.googleusercontent.com"
    # Set GOOGLE_CLIENT_SECRET in the control plane environment.
    allowed_domains = ["acme.com"]
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        auth:
          redirect_base_url: https://pgdog.acme.com
          google:
            client_id: your-client-id.apps.googleusercontent.com
            allowed_domains: [acme.com]
            secret:
              name: pgdog-oauth-secrets
              clientSecretKey: google-client-secret
    ```

## Google IAP auth

The control plane supports [Google Identity-Aware Proxy (IAP)](https://docs.cloud.google.com/iap/docs/concepts-overview) for authentication without any additional configuration.

### `audience`

Copy the exact **Signed Header JWT Audience** value from the Google Cloud IAP settings for the dashboard.

Default: **none** (required if using IAP auth)

### `assertion_header`

HTTP header containing the signed IAP assertion.

Default: **`x-goog-iap-jwt-assertion`**

### `issuer`

Expected issuer of the signed assertion.

Default: **`https://cloud.google.com/iap`**

### `max_token_length`

Maximum assertion length in bytes.

Default: **`16_384`**

### `key_url`

URL of the public keys used to verify IAP assertions.

Default: **`https://www.gstatic.com/iap/verify/public_key-jwk`**

### `clock_skew_secs`

Allowed clock skew in seconds when checking assertion timestamps.

Default: **`30`**

### Example

=== "control.toml"

    ```toml title="control.toml"
    [auth.iap]
    audience = "/projects/123456789/global/backendServices/987654321"
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        auth:
          iap:
            audience: "/projects/123456789/global/backendServices/987654321"
    ```

## MCP

The control plane comes with a built-in [MCP](../mcp.md) server which exposes tools for agents to debug PgDog deployments in production.

### `enabled` { #mcp_enabled }

Enable the Model Context Protocol endpoint at `/mcp`. Authentication is required, so agents won't be able to connect until configured.

Default: **`false`** (disabled)

### `tokens` { #mcp_tokens }

Allowed MCP Bearer tokens. Tokens can be configured here or in the control plane UI.

Default: **`empty`** (none, disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [mcp]
    enabled = true
    tokens = ["your-mcp-token"]
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        mcp:
          enabled: true
          tokens: ["your-mcp-token"]
    ```

## AWS RDS

The following settings configure the control plane's AWS RDS (Relational Database Service) integration.

### `refresh_interval_secs` { #rds_refresh_interval_secs }

How often to poll the AWS RDS API to fetch a list of RDS clusters and instances, in seconds.

Default: **`60`**

### `tags`

Only fetch info from RDS databases and clusters tagged with specific tags. This protects the RDS API from excessive polling when the number of databases in your AWS account is very high (e.g., thousands).

Default: **`{}`**

### Example

=== "control.toml"

    ```toml title="control.toml"
    [rds]
    refresh_interval_secs = 120

    [rds.tags]
    environment = "production"
    pgdog = "true"
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        rds:
          refresh_interval_secs: 120
          tags:
            environment: production
            pgdog: "true"
    ```

## Kubernetes settings

### `namespaces`

List of namespaces that the control plane should monitor for changes and scan for PgDog deployments. When not set, the control plane will monitor all namespaces.

Default: **`empty`** (all namespaces)

### `refresh_interval_secs` { #kube_refresh_interval_secs }

How often to poll the Kube API for all workloads, in seconds.

Default: **`15`** (15 seconds)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [kube]
    namespaces = ["staging", "prod"]
    refresh_interval_secs = 30
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        kube:
          namespaces: [staging, prod]
          refresh_interval_secs: 30
    ```

## DNS settings

The following settings configure control plane DNS-specific features.

### `refresh_interval_secs` { #dns_refresh_interval_secs }

How often to resolve database hostnames for DNS record changes. When a database's DNS changes, e.g., due to hardware failure, the control plane will send a `RECONNECT` [admin](../../administration/index.md) command to all PgDog processes connected to that database.

Default: **`30`** (30 seconds)

## AWS CloudWatch

The following settings configure how the control plane interacts with AWS CloudWatch to fetch RDS metrics.

### `refresh_interval_secs` { #cloudwatch_refresh_interval_secs }

How often, in seconds, to poll CloudWatch for database instance and cluster metrics.

Default: **`60`** (1 minute)

### `lookback_secs`

How many seconds of metrics to fetch per request. These will be displayed in the control plane dashboard and used for its internal tasks.

Default: **`3_600`** (1 hour)

### `period_secs`

CloudWatch aggregation period in seconds. This controls the granularity of metrics fetched from CloudWatch.

Default: **`60`** (60 seconds)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [cloudwatch]
    refresh_interval_secs = 300
    lookback_secs = 3600
    period_secs = 60
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        cloudwatch:
          refresh_interval_secs: 300
          lookback_secs: 3600
          period_secs: 60
    ```

## Internals

The following settings configure the control plane internal processes and limits. They typically don't need to be changed.

### `tick_secs`

How often, in seconds, the control plane internal state machine scans the world to calculate the state of each component. This doesn't fetch any new information from external APIs (e.g., RDS API, Kube API) and only uses already fetched and cached data.

Default: **`1`** (every second)

### `stale_after_secs`

How long to wait, in seconds, for a PgDog instance to report its status before it's marked as stale.

Default: **`5`** (5 seconds)

### `evict_after_secs`

After how long (in seconds) to remove a PgDog instance from the control plane internal store after it hasn't received any data from it. This is used to clean up any instances that didn't shut down gracefully.

Default: **`60`** (1 minute)

### `process_notify_interval_secs`

How often to send the current number of running processes in a PgDog deployment to each instance. PgDog instances use this information to [autoscale](autoscaling.md) their connection pools.

Default: **`60`** (every minute)

### `metrics_retention_secs`

How many seconds of metrics reported by each PgDog instance to keep in the control plane memory. These metrics are displayed in the control plane dashboard and are used for [alerts](alerts.md).

Reduce this setting if the control plane is using too much memory (RAM).

!!! note "QoS metrics"

    This setting applies to [QoS](../qos.md) (Quality of Service) metrics as well. If a PgDog deployment is reporting a large number of QoS metrics, the control plane may start using a lot of memory.

Default: **`300`** (5 minutes)

### `historical_metrics_retention_secs`

How long to keep historical metrics in 1-minute aggregates. These metrics are shown in the control plane dashboard. This setting applies to [QoS](../qos.md) metrics as well.

Default: **`172_800`** (48 hours)

### `query_history_limit`

Maximum number of unique queries to keep in memory to power [Query Plans](../plans.md). The query text is normalized, so queries with different parameters are not duplicated.

Default: **`1_000`**

### `query_plans_limit`

Maximum number of query plans to keep in the control plane per deployment. This allows you to check for [query plan](../plans.md) flips over time.

Set to `0` to disable query plan storage.

Default: **`100`**

### `slow_queries_threshold`

Query runtime threshold, in milliseconds, which classifies queries as slow. Slow queries are shown in the dashboard and can trigger automatic [alerts](alerts.md).

Default: **`5_000`** (5 seconds)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [store]
    tick_secs = 1
    stale_after_secs = 10
    evict_after_secs = 120
    process_notify_interval_secs = 60
    metrics_retention_secs = 600
    historical_metrics_retention_secs = 86400
    query_history_limit = 1000
    query_plans_limit = 50
    slow_queries_threshold = 2000
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        store:
          tick_secs: 1
          stale_after_secs: 10
          evict_after_secs: 120
          process_notify_interval_secs: 60
          metrics_retention_secs: 600
          historical_metrics_retention_secs: 86400
          query_history_limit: 1000
          query_plans_limit: 50
          slow_queries_threshold: 2000
    ```

## Automatic configuration reloading

The control plane can trigger automatic configuration reloading across PgDog deployments when configuration files change.

### `autoreload`

Automatically reload `pgdog.toml` and `users.toml` [configuration](../../configuration/index.md) files when they change.

Acceptable options:

- `immediately`
- `in_sync`

When set to `immediately`, the configuration is reloaded as soon as it's detected by each PgDog instance. When set to `in_sync`, the configuration is reloaded once _all_ PgDog instances belonging to the same deployment report a configuration change.

Default: **none** (disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [store]
    autoreload = "in_sync"
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        store:
          autoreload: in_sync
    ```

## Connection pool autoscaling

Enable/disable connection pool [autoscaling](autoscaling.md).

### `pool_size`

Scale the `pool_size`, `min_pool_size` and `default_pool_size` settings across all PgDog processes against a global maximum of server connections across all pods.

Default: **`false`** (disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [autoscaling]
    pool_size = true
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        autoscaling:
          pool_size: true
    ```

## Raft

This section configures [high availability](ha.md), powered by Raft.

If using our [Helm chart](installation.md#kubernetes), all the following settings are configured automatically.

### `token`

Authentication token used by the Raft peers to talk to each other. Requests without this token will be denied, protecting Raft endpoints from external/accidental misuse.

The token can also be configured via the `RAFT_TOKEN` environment variable.

Default: **none** (required)

### `storage_path`

Path to the file used for storing the Raft state on each control plane node. PgDog is using redb under the hood, so the file should (but doesn't have to) end with the `.redb` extension, e.g.: `/var/lib/pgdog-control/raft.redb`.

Default: **`raft.redb`** (`raft.redb` in `$PWD`)

### `cluster_name`

Name of the Raft cluster. Must be the same on all control plane nodes that belong to the same deployment.

Default: **`control2`**

### Raft members

This setting configures the Raft peers, including their unique IDs and network addresses.

#### `id`

Unique ID for the Raft node. This can also be set via the `RAFT_NODE_ID` environment variable.

Default: **none** (required)

### `address`

Address Raft peers use to reach this member, for example `http://10.0.0.1:8080`. These must be static or must be updated when the control plane nodes are redeployed.

Default: **none** (required)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [raft]
    cluster_name = "pgdog"
    storage_path = "/var/lib/pgdog-control/raft/raft.redb"

    [[raft.members]]
    id = 0
    address = "http://10.0.0.10:8080"

    [[raft.members]]
    id = 1
    address = "http://10.0.0.11:8080"

    [[raft.members]]
    id = 2
    address = "http://10.0.0.12:8080"
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    raft:
      enabled: true
      cluster_name: pgdog
    ```

## Alerts

The following settings configure automatic [alerts](alerts.md). Alerts are sent directly via an integration API. Currently, the only integration that's supported is [incident.io](https://incident.io).

### `evaluation_window_secs`

The size of the metrics window (in seconds) used to evaluate each alert's thresholds.

Default: **`300`** (5 minutes)

### Thresholds

#### `clients_waiting`

Alert when the average number of clients waiting for a connection reaches this deployment-wide total.

Default: **none** (disabled)

#### `cpu`

Alert when any instance's average CPU usage reaches this percentage (`0`–`100`).

Default: **none** (disabled)

### `memory`

Alert when any instance's average memory usage reaches this many MiB.

Default: **none** (disabled)

### `server_connections`

Alert when the average number of PostgreSQL connections reaches this deployment-wide total.

Default: **none** (disabled)

### `checkout_timeouts`

Alert when the deployment averages this many pool checkout timeouts per second or more.

Default: **none** (disabled)

### `slow_queries`

Create incidents for queries that reach the [slow query threshold](#slow_queries_threshold).

Default: **`false`** (disabled)

### incident.io

### `api_key`

incident.io API key with permission to create incidents. This can also be configured via the `INCIDENT_IO_API_KEY` environment variable.

Default: **none** (disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [alerts]
    evaluation_window_secs = 300

    [alerts.thresholds]
    clients_waiting = 10
    cpu = 90.0
    memory = 2048
    server_connections = 100
    checkout_timeouts = 5
    slow_queries = true
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        alerts:
          evaluation_window_secs: 300
          thresholds:
            clients_waiting: 10
            cpu: 90.0
            memory: 2048
            server_connections: 100
            checkout_timeouts: 5
            slow_queries: true
          incident_io:
            secret:
              name: pgdog-alert-secrets
              apiKeyKey: incident-io-api-key
    ```

## Slack

Send notifications for significant events to a [Slack](slack.md) channel.

### `bot_token`

Slack bot token with the `chat:write` permission. This can also be configured via the `SLACK_BOT_TOKEN` environment variable.

Default: **none** (disabled)

### `channel`

Slack channel ID or name for notifications.

Default: **none** (disabled)

### Example

=== "control.toml"

    ```toml title="control.toml"
    [slack]
    bot_token = "xoxb-your-bot-token"
    channel = "C0123456789"
    ```

=== "Helm chart"

    ```yaml title="values.yaml"
    control:
      config:
        slack:
          bot_token: "xoxb-your-bot-token"
          channel: "C0123456789"
    ```
