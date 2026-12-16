---
icon: material/book-open-variant
---

# Deployment configuration

Deployment configuration is a YAML file configuring the PgDog deployments, control plane, blue/green deployment settings, and secrets the operator should manage.

It's passed to both `create` and `destroy` operator commands, for example:

```bash
operator create --config deployment.yaml
```

## General settings

##### Example

```yaml title="deployment.yaml"
environment: production
control:
  name: pgdog-control
  namespace: staging
deployments:
  - name: pgdog
    namespace: staging
```

### `environment`

Deployment environment for PgDog pods.

Available values:

- `production`
- `development`

In `production`, the operator applies the configured placement and disruption protections. In `development`, placement and eviction are left to Kubernetes.

Default: **`production`**

## Control plane

Settings for the control plane deployment. All PgDog deployments in the same configuration file will share one control plane deployment.

##### Example

```yaml title="deployment.yaml"
control:
  name: pgdog-control
  namespace: staging
  version: main-ent
  image_digest: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
  raft: false
  image_pull_policy: if_not_present
  write_access: true
  config:
    workers: 2
    environment: staging
```

### `name`

Kubernetes name for the control plane.

Default: **none** (required)

### `namespace`

Kubernetes namespace for the control plane.

Default: **none** (required)

### `version`

Control plane Docker image tag.

Default: **`main-ent`**

### `image_digest`

Optional digest for the control plane Docker image. When set, the operator appends it to the versioned image reference (`<repository>:<version>@<digest>`).

Default: **none**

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

Existing AWS IAM role ARN for the managed ServiceAccount (EKS IRSA). The operator **will not** create an IAM role. Not setting this disables the control plane's access to AWS resources.

Default: **none**

### `write_access`

Configures the control plane Service Account to allow write operations on PgDog workloads in configured namespaces.

Default: **`false`**

### `resources` { #control-plane-resources }

CPU and memory requests and limits for the control plane container. See [Resources](#resources).

Default: **none** (operator defaults)

### `env`

Environment variables for the control plane container. Values set here override operator defaults.

Default: **`{}`**

### `config`

Runtime configuration loaded into the control plane pod. See [control plane configuration](../../enterprise_edition/control_plane/configuration.md).

Default: **none** (default settings)

### Gateway

Settings for exposing the control plane's web dashboard through an existing Kubernetes Gateway (e.g., Envoy) with HTTPS. This is optional, and if not set, disables external access to the dashboard.

##### Example

```yaml title="deployment.yaml"
control:
  name: pgdog-control
  namespace: staging
  gateway:
    name: envoy-gw
    namespace: default
    hostname: pgdog-control.example.com
```

### `name`

Name of the existing Gateway.

Default: **none** (required)

### `namespace`

Namespace of the existing Gateway.

Default: **none** (required)

### `hostname`

DNS hostname for the HTTPS listener. This is what will be used by browsers to connect to the control plane and by `cert-manager` to issue a TLS certificate.

Default: **none** (required)

### Gateway proxy

If the Gateway proxy pods (e.g., Envoy pods) are running in a different namespace, this section allows you to configure the control plane Network Policy to allow HTTP traffic from those pods to the control plane port.

##### Example

```yaml title="deployment.yaml"
control:
  name: pgdog-control
  namespace: staging
  gateway:
    name: envoy-gw
    namespace: default
    hostname: pgdog-control.example.com
    proxy:
      namespace: envoy-gateway-system
      labels:
        app.kubernetes.io/component: proxy
```

#### `namespace`

Namespace of the Gateway proxy pods.

Default: **`envoy-gateway-system`**

#### `labels`

Pod labels used by the control NetworkPolicy. An empty map allows every pod in the configured namespace.

Default: **`{}`**

## Secrets

The deployment configuration allows you to specify references to values stored in an external [secrets](secrets.md) store, e.g., AWS Secrets Manager or a Kubernetes Secret.

This is optional, although highly recommended to avoid storing secrets in the configuration file.

##### Example

=== "ASM"

    ```yaml title="deployment.yaml"
    secrets:
      provider: aws
      secret_id: arn:aws:secretsmanager:us-west-2:123456789012:secret:pgdog
    ```

=== "Kube Secret"

    ```yaml title="deployment.yaml"
    secrets:
      provider: kubernetes
      name: pgdog-secrets
      namespace: staging
    ```

### `provider`

Secret store provider. Available values:

- `aws`
- `kubernetes`

Default: **none** (required)

### `secret_id`

ARN of the secret in AWS Secrets Manager. Used with `provider: aws`.

Default: **none** (required for AWS)

### `name`

Name of the Kubernetes Secret. Used with `provider: kubernetes`.

Default: **none** (required for Kubernetes)

### `namespace`

Namespace of the Kubernetes Secret. When omitted, uses the default namespace.

Default: **none** (default namespace)

## Deployments

Settings for each PgDog deployment in the configuration.

##### Example

```yaml title="deployment.yaml"
deployments:
  - name: pgdog
    namespace: staging
    deployment_type: sharding
    version: main-ent
    image_digest: sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
    dns: pgdog.acme.net
    public: true
    replicas: 2
    image_pull_policy: always
    node_group:
      eks: pgdog-node-group
    aws_role_arn: arn:aws:iam::123456789012:role/pgdog
    wal_volume_size:
      gibibytes: 1
```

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

Using the `sharding` type will deploy PgDog as a StatefulSet, which allows external storage for the [two-phase commit](../../features/sharding/2pc/index.md) WAL and stable identifiers for each pod for [unique ID](../../features/sharding/unique-ids.md) generation.

Default: **`load_balancer`**

### `version`

PgDog Docker image tag.

Default: **`main-ent`**

### `image_digest`

Optional digest for the PgDog Docker image. When set, the operator appends it to the versioned image reference (`<repository>:<version>@<digest>`).

Default: **none**

### `dns`

Optional DNS hostname for the PgDog workload. If configured, the operator will create an A record in Route53 which points to the Service hostname in Kube.

Default: **none**

### `public`

Creates a public load balancer for the PgDog Service (e.g., AWS NLB), allowing applications from outside the Kubernetes cluster (and AWS account) to connect to it.

Default: **`false`**

### `config`

PgDog configuration (`pgdog.toml`) and users configuration (`users.toml`). See [PgDog configuration](../../configuration/index.md) for reference.

To avoid configuring PgDog inline, you can pass relative or absolute paths to the configuration files, which the operator will load at runtime:

```yaml
deployments:
  - name: pgdog
    namespace: staging
    config:
      config_path: pgdog.toml
      users_path: users.toml
```

Default: **none** (default values)

### `resources` { #deployment-resources }

CPU and memory requests and limits for the PgDog container. See [Resources](#resources).

Default: **none** (operator defaults)

### `replicas`

Number of PgDog pods in a Deployment or StatefulSet.

Default: **`2`**

### `image_pull_policy`

Pull policy for the PgDog image. Available values:

- `always`
- `if_not_present` (default)
- `never`

Default: **none** (Kubernetes default)

### `node_group`

Deploy into a specific node group or Karpenter node pool. Available selectors:

- `eks`: EKS node group name (`eks.amazonaws.com/nodegroup`)
- `karpenter_node_pool`: Karpenter NodePool name (`karpenter.sh/nodepool`)
- `custom_label`: custom node label, `{ key: "...", value: "..." }`

Default: **none**

##### Example

=== "EKS"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        node_group:
          eks: pgdog-node-group
    ```

=== "Karpenter NodePool"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        node_group:
          karpenter_node_pool: pgdog
    ```

=== "Custom label"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        node_group:
          custom_label:
            key: example.com/node-group
            value: pgdog
    ```

### `aws_role_arn`

Existing AWS IAM role ARN for the managed ServiceAccount (EKS IRSA). The operator **will not** create an IAM role. Not setting this disables PgDog's access to AWS resources, e.g., `rds:connect` permissions needed for `server_auth = "rds_iam"`.

Default: **none**

### `wal_volume_size`

In `sharding` mode, the size of each replica's persistent volume claim used for two-phase commit WAL storage. See [Storage size](#storage-size).

Default: **none**

## Network policy

Network policy controlling network access to the PgDog deployment.

##### Example

=== "Pods"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - ports:
                - pgdog
              from:
                - pod_selector:
                    match_labels:
                      app.kubernetes.io/name: api
    ```

=== "Namespaces"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - ports:
                - pgdog
              from:
                - namespace_selector:
                    match_labels:
                      kubernetes.io/metadata.name: apps
                  pod_selector:
                    match_labels:
                      app.kubernetes.io/name: api
    ```

=== "IP addresses"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - ports:
                - pgdog
              from:
                - ip_block:
                    cidr: 10.0.0.0/8
                    except:
                      - 10.1.0.0/16
    ```

=== "Egress"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          egress:
            - ports:
                - any
              to:
                - ip_block:
                    cidr: 10.0.0.0/8
    ```

### `ingress`

Ingress rules. Each rule matches any listed source and any listed port. An empty source or port list matches all sources or ports, respectively.

Default: **`[]`** (allow all)

### `egress`

Egress rules for PgDog pods. Similar to `ingress`. By default, all egress is allowed, which is recommended for most deployments. PgDog only connects to databases configured in `pgdog.toml`.

Default: **none** (allow all)

### Ports

Ports are referenced by name instead of number so the operator can resolve them from the deployment configuration. The referenced port must be configured for the deployment.

Available values:

- `any`: any TCP port
- `pgdog`: PgDog client port (`general.port`)
- `metrics`: OpenMetrics port (`general.openmetrics_port`)
- `healthcheck`: healthcheck port (`general.healthcheck_port`)
- `http`: control plane HTTP port

An empty port list matches all ports. For control plane ingress rules, only `http` is supported.

### Label selector operators

##### Example

=== "In"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - from:
                - pod_selector:
                    match_expressions:
                      - key: app.kubernetes.io/component
                        operator: In
                        values:
                          - api
    ```

=== "NotIn"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - from:
                - pod_selector:
                    match_expressions:
                      - key: app.kubernetes.io/component
                        operator: NotIn
                        values:
                          - api
    ```

=== "Exists"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - from:
                - pod_selector:
                    match_expressions:
                      - key: app.kubernetes.io/component
                        operator: Exists
    ```

=== "DoesNotExist"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        network_policy:
          ingress:
            - from:
                - pod_selector:
                    match_expressions:
                      - key: app.kubernetes.io/component
                        operator: DoesNotExist
    ```

## Blue/Green deployments

The Kube operator supports deploying PgDog using the blue/green strategy, creating a new deployment and moving application traffic to it with zero downtime.

To make deployments part of a blue/green deployment, you can tag them as being part of the same group:

##### Example

```yaml title="deployments.yaml"
groups:
  - name: pgdog
    namespace: staging
    active:
      name: pgdog-blue
      namespace: staging
    inactive:
      name: pgdog-green
      namespace: staging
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

## Resources { #resources }

CPU and memory requests and limits for control plane and PgDog deployment containers.

##### Example

```yaml title="deployment.yaml"
deployments:
  - name: pgdog
    namespace: staging
    resources:
      requests:
        cpu:
          millicores: 500
        memory:
          mebibytes: 512
      limits:
        cpu:
          cores: 2
        memory:
          gibibytes: 2
```

### `requests`

Resource requests for the container.

Default: **none**

### `limits`

Resource limits for the container.

Default: **none**

### Resource amounts

#### `cpu`

CPU amount. See [CPU](#cpu-amount).

Default: **none**

#### `memory`

Memory amount. See [Storage size](#storage-size).

Default: **none**

### CPU { #cpu-amount }

CPU amount.

##### Example

=== "Cores"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            cpu:
              cores: 2
          limits:
            cpu:
              cores: 2
    ```

=== "Millicores"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            cpu:
              millicores: 500
          limits:
            cpu:
              millicores: 500
    ```

### Storage size

Storage or memory amount.

##### Example

=== "Bytes"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            memory:
              bytes: 1000000
          limits:
            memory:
              bytes: 1000000
    ```

=== "Kibibytes"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            memory:
              kibibytes: 1024
          limits:
            memory:
              kibibytes: 1024
    ```

=== "Mebibytes"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            memory:
              mebibytes: 512
          limits:
            memory:
              mebibytes: 512
    ```

=== "Gibibytes"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            memory:
              gibibytes: 2
          limits:
            memory:
              gibibytes: 2
    ```

=== "Tebibytes"

    ```yaml title="deployment.yaml"
    deployments:
      - name: pgdog
        namespace: staging
        resources:
          requests:
            memory:
              tebibytes: 1
          limits:
            memory:
              tebibytes: 1
    ```

## Labels

Additional Kubernetes labels applied to pods, service, service account, etc. These can be used to label workloads so they can be discovered by other Kube operators, e.g., Prometheus exporter, Datadog agent, etc.

##### Example

Apply labels to pods only:

```yaml title="deployment.yaml"
deployments:
  - name: pgdog
    namespace: staging
    labels:
      scope: pod
      values:
        pgdog.dev/test-color: blue
```

### `scope`

The labels will be applied to specified resources only. Available values:

- `all`: all resources created by the operator which support labels
- `workload`: the Deployment or StatefulSet metadata
- `pod`: pod template metadata
- `service`: Deployment / StatefulSet Service, including active blue/green Service
- `service_account`: the deployment ServiceAccount

Default: **none** (required)

### `values`

Label key-value pairs.

Default: **none** (required)
