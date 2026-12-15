---
icon: material/filter-cog
---

# Operator configuration

The Kubernetes operator is configured using a TOML configuration file. By default, the config is loaded from a file called `operator.toml` in the current working directory (`$PWD`).

To use a different path, pass it via the `--config` argument to the operator at startup, e.g.:

```bash
operator --config /etc/pgdog-operator/config.toml --help
```

## General settings

### `cluster_name`

Name of the Kubernetes cluster the operator manages. This doesn't have to match the cluster name in AWS/Azure/GCP/etc., but it must be unique across your fleet of managed clusters.

Default: **none** (required)

### `namespaces`

Namespaces in which the operator is allowed to manage PgDog and control plane resources. The operator will watch for resource changes in those namespaces while running.

Default: **`none`** (default namespace)

### Example

```toml title="operator.toml"
cluster_name = "pgdog-prod"
namespaces = ["staging", "prod"]
```

## Storage

Settings for the Kubernetes Secret used to store operator-generated values. These values are re-used across deployments, making them idempotent.

### `secret_name`

Name of the Kubernetes Secret used to store operator-generated values.

Default: **`pgdog-operator`**

### `secret_namespace`

Namespace of the Kubernetes Secret. When not set, defaults to the default namespace.

Default: **none** (default namespace)

### Example

```toml title="operator.toml"
cluster_name = "pgdog-prod"

[storage]
secret_name = "pgdog-operator"
secret_namespace = "staging"
```

## DNS

### `hosted_zone_id`

Route 53 hosted zone ID used for DNS records and ACM validation. This is required if you allow the operator to manage DNS records for PgDog and control plane deployments.

Default: **none**

### `ttl`

TTL (time-to-live) for all DNS records managed by the operator, in seconds.

Default: **`60`**

### Example

```toml title="operator.toml"
cluster_name = "pgdog-prod"

[dns]
hosted_zone_id = "Z02774561036RDZXXL5TW"
ttl = 60
```

## Timeouts

### `certificate_validation_seconds`

Timeout for ACM (AWS Certificate Manager) validation. Certificates are validated using the DNS-01 method, which is usually very quick.

Default: **`1800`** (30 minutes)

### `load_balancer_hostname_seconds`

Timeout for waiting for Kubernetes to publish a load balancer hostname. This depends on how fast the AWS LB controller can create a load balancer, which is usually very quick.

Default: **`600`** (10 minutes)

### `blue_green_failover_seconds`

Timeout for waiting for a PgDog blue/green deployment failover to complete.

Default: **`600`** (10 minutes)

### Example

```toml title="operator.toml"
cluster_name = "pgdog-prod"

[timeouts]
certificate_validation_seconds = 1800
load_balancer_hostname_seconds = 600
blue_green_failover_seconds = 600
```
