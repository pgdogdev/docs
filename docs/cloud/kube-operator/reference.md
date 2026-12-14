# Deployment configuration

Deployment configuration is a TOML file configuration the PgDog deployments, control plane, blue/green deployment settings, and secrets the operator should manage.

It's passed to both `create` and `destroy` operator commands, for example:

```bash
operator create --config deployment.toml
```

## General settings

### `environment`

Deployment environment for PgDog pods.

Available values:

- `production`
- `development`

In `production`, the operator applies the configured placement and disruption protections. In `development`, placement and eviction are left to Kubernetes.

Default: **`production`**

### Example

```toml title="deployment.toml"
environment = "production"

[control]
name = "pgdog-control"
namespace = "staging"

[[deployments]]
name = "pgdog"
namespace = "staging"
```

## Control plane

Settings for the control plane deployment.

### `name`

Kubernetes name for the control plane.

Default: **none** (required)

### `namespace`

Kubernetes namespace for the control plane.

Default: **none** (required)

### `version`

Control plane Docker image tag.

Default: **`main-ent`**

### `raft`

Enable Raft with three replicas. If not set, defaults to `false` and disables Raft, deploying the control plane as a single pod, non-HA, deployment.

Default: **`false`**

### `image_pull_policy`

Image pull policy for the control plane image. Available values:

- `always`
- `if_not_present` (default)
- `never`

Default: **`if_not_present`**

### `aws_role_arn`

Existing AWS IAM role ARN for the managed ServiceAccount (EKS IRSA). The operator **will not** create an IAM role. Not setting this disables the control plane access to AWS resources.

Default: **none**

### `write_access`

Configures the control plane Service Account to allow write operations on PgDog workloads in configured namespaces.

Default: **`false`**

### `env`

Environment variables for the control plane container. Values set here override operator defaults.

Default: **`{}`**

### `config`

Runtime configuration loaded into the control plane pod. See [control plane configuration](../../enterprise_edition/control_plane/configuration.md).

Default: **none** (default settings)

### Example

```toml title="deployment.toml"
[control]
name = "pgdog-control"
namespace = "staging"
version = "main-ent"
raft = false
image_pull_policy = "if_not_present"
write_access = true

[control.config]
workers = 2
environment = "staging"
```

### Gateway

Settings for exposing the control plane's web dashboard through an existing Kubernetes Gateway (e.g., Envoy) with HTTPS. This is optional, and if not set, disables external access to the dashboard.

### `name`

Name of the existing Gateway.

Default: **none** (required)

### `namespace`

Namespace of the existing Gateway.

Default: **none** (required)

### `hostname`

DNS hostname for the HTTPS listener. This is what will be used by browsers to connect to the control plane and by `cert-manager` to issue a TLS certificate.

Default: **none** (required)

### Example

```toml title="deployment.toml"
[control.gateway]
name = "envoy-gw"
namespace = "default"
hostname = "pgdog-control.example.com"
```

### Gateway proxy

If the Gateway proxy pods (e.g., Envoy pods) are running in a different namespace, this section allows to configure the control plane Network Policy to allow HTTP traffic from those pods to the control plane port.

#### `namespace`

Namespace of the Gateway proxy pods.

Default: **`envoy-gateway-system`**

#### `labels`

Pod labels used by the control NetworkPolicy. An empty map allows every pod in the configured namespace.

Default: **`{}`**

### Example

```toml title="deployment.toml"
[control.gateway.proxy]
namespace = "envoy-gateway-system"
labels = { "app.kubernetes.io/component" = "proxy" }
```

## Secrets

The deployment configuration allows to specify references to values stored in an external [secrets](secrets.md) store, e.g., AWS Secrets Manager or a Kubernetes Secret.

This is optional, although highly recommended to avoid storing secrets in the configuration file.

### `provider`

Secret store provider. Available values:

- `aws`
- `kubernetes`

Default: **none** (required)

### `secret_id`

ARN of the secret in AWS Secrets Manager. Used with `provider = "aws"`.

Default: **none** (required for AWS)

### `name`

Name of the Kubernetes Secret. Used with `provider = "kubernetes"`.

Default: **none** (required for Kubernetes)

### `namespace`

Namespace of the Kubernetes Secret. When omitted, uses the default namespace.

Default: **none** (default namespace)

### Example

=== "ASM"

    ```toml title="deployment.toml"
    [secrets]
    provider = "aws"
    secret_id = "arn:aws:secretsmanager:us-west-2:123456789012:secret:pgdog"
    ```

=== "Kube Secret"

    ```toml title="deployment.toml"
    [secrets]
    provider = "kubernetes"
    name = "pgdog-secrets"
    namespace = "staging"
    ```

## Deployments

Settings for each PgDog deployment in the configuration.

### `name`

Kubernetes name for the deployment.

Default: **none** (required)

### `namespace`

Kubernetes namespace for the deployment.

Default: **none** (required)

### `deployment_type`

PgDog deployment type.

Available values:

- `load_balancer`: load balancer, connection pooler (default)
- `sharding`: sharding proxy

Using the `load_balancer` type will deploy PgDog as a Kubernetes Deployment.

Using the `sharding` type will deploy PgDog as a StatefulSet, which allows external storage for the [two-phase commit](../../../features/sharding/2pc.md) WAL and stable identifiers for each pod for [unique ID](../../../features/sharding/unique-id.md) generation.

Default: **`load_balancer`**

### Example

```toml title="deployment.toml"
[[deployments]]
name = "pgdog"
namespace = "staging"
deployment_type = "load_balancer"
```

### `version`

PgDog Docker image tag.

Default: **`main-ent`**

### `dns`

Optional DNS hostname for the PgDog workload. If configured, the operator will create an A record in Route53 which points to the Service hostname in Kube.

Default: **none**

### `public`

Creates a public load balancer for the PgDog Service (e.g., AWS NLB), allowing applications from outside the Kubernetes cluster (and AWS account) to connect to it.

Default: **`false`**

### `config`

PgDog configuration (`pgdog.toml`) and users configuration (`users.toml`). See [PgDog configuration](../../configuration/index.md) for reference.

To avoid configuring PgDog inline, you can pass relative or absolute paths to the configuration files, which the operator will load at runtime:

```toml
[deployments.config]
config_path = "pgdog.toml"
users_path = "users.toml"
```

Default: **none** (default values)

### `replicas`

Number of PgDog pods in a Deployment or StatefulSet.

Default: **`2`**

### `image_pull_policy`

Pull policy for the PgDog image. Available values:

- `always`
- `if_not_present` (default)
- `never`

Default: **none** (Kubernetes default)

### `aws_role_arn`

Existing AWS IAM role ARN for the managed ServiceAccount (EKS IRSA). The operator **will not** create an IAM role. Not setting this disables PgDog's access to AWS resources, e.g., `rds:connect` permissions needed for `server_auth = "rds_iam"`.

Default: **none**

### `wal_volume_size`

In `sharding` mode, the size of each replica's persistent volume claim used for two-phase commit WAL storage. See [Storage size](#storage-size).

Default: **none**

### Example

```toml title="deployment.toml"
[[deployments]]
name = "pgdog"
namespace = "staging"
deployment_type = "sharding"
version = "main-ent"
dns = "pgdog.acme.net"
public = true
replicas = 2
image_pull_policy = "always"
aws_role_arn = "arn:aws:iam::123456789012:role/pgdog"
wal_volume_size = { gibibytes = 1 }
```

## Network policy

Network policy controlling network access to the PgDog deployment.

##### Example

```toml title="deployment.toml"
[[deployments.network_policy.ingress]]
ports = [
  { protocol = "TCP", port = 6432 },
]

# Only allow pods in the apps namespace to connect to PgDog.
[[deployments.network_policy.ingress.from]]
namespace_selector = { match_labels = { "kubernetes.io/metadata.name" = "apps" } }

[[deployments.network_policy.egress]]
ports = [
  { protocol = "TCP", port = 5432 },
]

[[deployments.network_policy.egress.to]]
ip_block = { cidr = "10.0.0.0/8" }
```

### `ingress`

Ingress rules. Each rule matches any listed source and any listed port. An empty source or port list matches all sources or ports, respectively.

Default: **`[]`**

### `egress`

Egress rules for PgDog pods. Similar to `ingress`. By default, all egress is allowed, which is recommended for most deployments. PgDog only connects to databases configured in `pgdog.toml`.

Default: **none** (all egress allowed)

### Ingress rule

#### `from`

Traffic sources. See [Peer](#peer).

Default: **`[]`** (all sources)

#### `ports`

Destination ports. See [Policy port](#policy-port).

Default: **`[]`** (all ports)

### Egress rule

#### `to`

Traffic destinations. See [Peer](#peer).

Default: **`[]`** (all destinations)

#### `ports`

Destination ports. See [Policy port](#policy-port).

Default: **`[]`** (all ports)

### Peer

A traffic source or destination for one network policy rule. Available forms:

- `pods`: pods selected within the policy's namespace
- `namespaces`: pods in the selected namespaces, optionally narrowed by pod labels
- `addresses`: an address range, optionally excluding subranges

#### `pod_selector`

Label selector for pods. Used with `pods` and optionally with `namespaces`. See [Label selector](#label-selector).

Default: **none**

#### `namespace_selector`

Label selector for namespaces. Used with `namespaces`.

Default: **none** (required for `namespaces`)

#### `ip_block`

Address range. Used with `addresses`. See [IP block](#ip-block).

Default: **none** (required for `addresses`)

### Label selector

All labels and expressions must match. An empty selector matches every label set.

#### `match_labels`

Label key-value pairs.

Default: **`{}`**

#### `match_expressions`

Label selector requirements. See [Selector requirement](#selector-requirement).

Default: **`[]`**

### Selector requirement

#### `key`

Label key.

Default: **none** (required)

#### `operator`

Selector operator. Available values:

- `In`
- `NotIn`
- `Exists`
- `DoesNotExist`

Default: **none** (required)

#### `values`

Label values. Used with `In` and `NotIn`. Omit for `Exists` and `DoesNotExist`.

Default: **`[]`**

### IP block

An IPv4 or IPv6 CIDR range with optional excluded subranges.

#### `cidr`

CIDR range.

Default: **none** (required)

#### `except`

Excluded subranges.

Default: **`[]`**

### Policy port

A destination port. Omitting the port matches all ports of the given protocol.

#### `protocol`

Protocol. Available values:

- `TCP`
- `UDP`
- `SCTP`

Default: **`TCP`**

#### `port`

Port number or name.

Default: **none** (all ports of the protocol)

## Blue/Green deployments

The Kube operator supports deploying PgDog using the blue/green strategy, creating a new deployment and moving application traffic to it with zero downtime.

To make deployments part of a blue/green deployment, you can tag them as being part of the same group, for example:

```toml title="deployments.toml"
[[groups]]
name = "pgdog"
namespace = "staging"
active = { name = "pgdog-blue", namespace = "staging" }
inactive = { name = "pgdog-green", namespace = "staging" }
```

### `name`

Kubernetes Service name shared by both deployments. This name doesn't change between deployments and applications should connect to this Service and not the Services created for each PgDog deployment.

Default: **none** (required)

### `namespace`

Kubernetes namespace of the shared Service.

Default: **none** (required)

### `active`

Active deployment reference. See [Deployment reference](#deployment-reference).

Default: **none** (required)

### `inactive`

Inactive deployment reference. See [Deployment reference](#deployment-reference).

Default: **none** (required)

### `dns`

Optional DNS hostname for the shared Service. If configured, the operator will create a Route53 A record pointing to the Kubernetes Service cluster IP.

Default: **none**

### Deployment reference

#### `name`

Name of the referenced deployment.

Default: **none** (required)

#### `namespace`

Kubernetes namespace of the referenced deployment.

Default: **none** (required)

## Resources

CPU and memory requests and limits for containers.

### `requests`

Resource requests for the container.

Default: **none** (see container defaults under [Control plane](#control-plane) and [Workload](#workload))

### `limits`

Resource limits for the container.

Default: **none** (see container defaults under [Control plane](#control-plane) and [Workload](#workload))

### Example

```toml title="deployment.toml"
[deployments.resources.requests]
cpu = { millicores = 500 }
memory = { mebibytes = 512 }

[deployments.resources.limits]
cpu = { cores = 2 }
memory = { gibibytes = 2 }
```

### Resource amounts

#### `cpu`

CPU amount. See [CPU](#cpu).

Default: **none**

#### `memory`

Memory amount. See [Storage size](#storage-size).

Default: **none**

### CPU

Available forms:

- `cores`: whole CPU cores
- `millicores`: thousandths of a CPU core

### Storage size

Available forms:

- `bytes`
- `kibibytes`
- `mebibytes`
- `gibibytes`
- `tebibytes`

## Labels

Additional Kubernetes labels sharing one scope. The operator's identity labels take precedence.

### `scope`

Label scope. Available values:

- `all`: all four destinations
- `workload`: the Deployment or StatefulSet metadata
- `pod`: the workload's pod template metadata
- `service`: Services for this workload, including headless and active blue/green Services
- `service_account`: the workload's managed ServiceAccount

Default: **none** (required)

### `values`

Label key-value pairs.

Default: **none** (required)

### Example

```toml title="deployment.toml"
[deployments.labels]
scope = "pod"
values = { "pgdog.dev/test-color" = "blue" }
```

## TLS

TLS credentials for client connections to PgDog.

### `certificate`

DER-encoded X.509 certificate.

Default: **none** (required when `tls` is set)

### `private_key`

DER-encoded PKCS#8 private key.

Default: **none** (required when `tls` is set)

## Node group

Selection of a node group or Karpenter NodePool. Available forms:

- `eks`: EKS node group name
- `karpenter_node_pool`: Karpenter NodePool name
- `custom_label`: `{ key = "...", value = "..." }`

### Example

```toml title="deployment.toml"
[[deployments]]
name = "pgdog"
namespace = "staging"
node_group = { eks = "pgdog-node-group" }
```
