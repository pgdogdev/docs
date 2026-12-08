---
icon: material/filter-cog
---

# Configuration

Just like PgDog, the control plane is configured using a TOML configuration file. By default, the config is loaded from a file called `control.toml`, located in the current working directory (`$PWD`).

Alternatively, you can set the `CONTROL_CONFIG` environment variable with the absolute or relative path to the configuration file.

## Example

The control plane comes with its own [Helm chart](installation.md#kubernetes). All configuration is documented with both the TOML and chart examples, and follow similar hierarchy, e.g.:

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

### `ip_allowlist`

List of IPs (both IPv4 and IPv6 supported) which are allowed to connect to the control plane PgDog API.

### `allowed_cidrs`

Instead of using explicit IP addresses, specify CIDR ranges allowed to communicate with the control plane using the PgDog API.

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

Lits of allowed Bearer tokens allowed to use to the PgDog API. When configured, PgDog processes won't be able to connect to the control plane unless their [token](../../../configuration/pgdog.toml/control.md#token) matches this list.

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

Default: **`[]`** (no restrictions)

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

Default: **`[]`** (Google auth disabled)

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

Default: **`[]`** (none, disabled)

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

How often to poll the AWS RDS API to fetch list of RDS clusters and instances, in seconds.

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

Default: **`[]`** (all namespaces)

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

The following settings configure the control plane internal processes. They typically don't need to be changed.

### `tick_secs`

Seconds between checks for stale and expired instances.

Default: **`1`**

### `stale_after_secs`

Seconds without a report before an instance is marked stale.

Default: **`5`**

### `evict_after_secs`

Seconds without a report before an instance is removed from the store.

Default: **`60`**

### `process_notify_interval_secs`

Seconds between process-count updates sent to running PgDog instances.

Default: **`60`**

### `metrics_retention_secs`

Seconds to keep real-time metrics for each instance.

Default: **`300`** (5 minutes)

### `historical_metrics_retention_secs`

Seconds to keep one-minute metrics, including QoS.

Default: **`172_800`** (48 hours)

### `query_history_limit`

Maximum distinct query texts to keep per deployment.

Default: **`1_000`**

### `query_plans_limit`

Maximum query plans to keep per deployment. Set to `0` to disable storage.

Default: **`100`**

### `slow_queries_threshold`

Minimum query duration in milliseconds to classify a query as slow.

Default: **`5_000`** (5 seconds)

### `autoreload`

Reload changed configuration `immediately` per instance or `in_sync` once every instance reports a change.

Default: **none** (disabled)

## `[autoscaling]`

### `pool_size`

Divide configured pool sizes across the PgDog processes in each deployment.

Default: **`false`**

## `[helm]`

### `chart`

Chart used to install or upgrade PgDog deployments.

Default: **`pgdog`**

### `repo`

Local Helm repository name for the PgDog chart.

Default: **`pgdogdev`**

### `repo_url`

Helm repository URL registered at startup.

Default: **`https://helm.pgdog.dev`**

## `[raft]`

This section enables [high availability](ha.md). In Helm, `raft.enabled: true` configures three members and their storage.

### `token`

Shared token for Raft peer requests. Use printable ASCII characters without spaces.

Default: **`RAFT_TOKEN`** (required when Raft is enabled). Helm generates a token if omitted.

### `storage_path`

Path to this node's durable Raft database.

Default: **`raft.redb`** (under `raft.persistence.mountPath` in Helm)

### `cluster_name`

Name shared by all nodes in the Raft cluster.

Default: **`control2`** (Helm release name in the chart)

### `sequence_cache_size`

Number of values reserved per sequence in each Raft write. Must be positive.

Default: **`1_000`**

## `[[raft.members]]`

List each initial cluster member once. All nodes use the same list at bootstrap.

### `id`

Unique numeric node ID. Set `RAFT_NODE_ID` to the local member's ID.

Default: **required per member**

### `address`

Address peers use to reach this member, for example `http://control-0:8080`.

Default: **required per member**

## `[alerts]`

Alerts require an incident.io integration and at least one configured threshold.

### `evaluation_window_secs`

Seconds of metrics to average when evaluating thresholds.

Default: **`300`** (5 minutes)

## `[alerts.thresholds]`

### `clients_waiting`

Alert when the average number of clients waiting for a connection reaches this deployment-wide total.

Default: **none**

### `cpu`

Alert when any instance's average CPU usage reaches this percentage (`0`–`100`).

Default: **none**

### `memory`

Alert when any instance's average memory usage reaches this many MiB.

Default: **none**

### `server_connections`

Alert when the average number of open PostgreSQL connections reaches this deployment-wide total.

Default: **none**

### `checkout_timeouts`

Alert when the deployment averages this many pool checkout timeouts per second or more.

Default: **none**

### `slow_queries`

Create incidents for queries that reach the store's [slow query threshold](#slow_queries_threshold).

Default: **`false`**

## `[alerts.incident_io]`

### `api_key`

incident.io API key with permission to create incidents.

Default: **`INCIDENT_IO_API_KEY`** (required when this section is configured)

## `[slack]`

Slack notifications require both a bot token and a channel.

### `bot_token`

Slack bot token with the `chat:write` permission.

Default: **`SLACK_BOT_TOKEN`** or **none**

### `channel`

Slack channel ID or name for notifications.

Default: **`SLACK_CHANNEL`** or **none**
