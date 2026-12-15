---
icon: material/kubernetes
---

# Kubernetes operator

!!! note "New and experimental"

    The Kubernetes operator is new, experimental and unfinished. We build everything in the open, so we are making it available today, but please don't use it in production yet.

To make PgDog on-prem deployments easier, we built our own Kubernetes operator which controls the entire lifecycle of [PgDog](../../index.md) and its [control plane](../../enterprise_edition/control_plane/index.md) deployments.

It's distributed as a Docker image, and has its own [Helm chart](https://github.com/pgdogdev/helm-operator):

=== "Docker image"

    ```bash
    docker run \
      ghcr.io/pgdogdev/pgdog-enterprise/operator:main-ent --help
    ```

## How it works

The operator is an application that directly communicates with Kubernetes using its API. It can create and update PgDog and control plane deployments, without using Helm charts or other CI/CD tools, e.g., FluxCD.

Just like PgDog itself, the Kube operator is configured with YAML. Both PgDog and the control plane can be deployed using a single configuration file and the operator will make sure the configuration for both is correct.

### Example

A PgDog & control plane deployment configured with the operator can look as simple as:

```yaml title="config.yaml"
control:
  name: pgdog-control
  namespace: staging
deployments:
  - name: pgdog
    namespace: staging
    workload:
      config:
        pgdog_config: pgdog.toml
        users_config: users.toml
```

This configuration will create the following resources:

| Component(s)  | Resource              | Description                                                                                                       |
| ------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Operator      | `Secret`              | Operator storage Secret (`pgdog-operator` by default) for generated values such as a self-signed TLS certificate. |
| PgDog         | `Deployment`          | PgDog Deployment                                                                                                  |
| PgDog         | `Service`             | `ClusterIP` client Service for PgDog.                                                                             |
| PgDog         | `Secret`              | Configuration Secret containing `pgdog.toml`, `users.toml`, TLS certificate/key, etc.                             |
| PgDog         | `ServiceAccount`      | Managed ServiceAccount for the deployment.                                                                        |
| PgDog         | `Role`, `RoleBinding` | RBAC for the deployment ServiceAccount.                                                                           |
| PgDog         | `PodDisruptionBudget` | Pod disruption budget for the production deployment.                                                              |
| Control plane | `StatefulSet`         | Single-replica control plane workload.                                                                            |
| Control plane | `Service`             | `ClusterIP` Service for the control HTTP API and dashboard.                                                       |
| Control plane | `Service`             | `Headless` Service for the control StatefulSet.                                                                   |
| Control plane | `Secret`              | Configuration Secret containing `control.toml`.                                                                   |
| Control plane | `ServiceAccount`      | Control plane ServiceAccount.                                                                                     |
| Control plane | `Role`, `RoleBinding` | RBAC in the control and PgDog namespaces.                                                                         |
| Control plane | `NetworkPolicy`       | Network policy allowing PgDog pods to reach the control plane.                                                    |

## Why build a Kube operator

With great DevOps tools like Helm, FluxCD and Terraform that already exist, you're probably wondering why we built a custom operator in the first place.

### Type-safe configuration

New PgDog features are released almost weekly. Most features are gated behind configuration settings, which are updated frequently.

Our [Helm chart](../../installation.md#kubernetes), which most of our users currently use to deploy PgDog in production, doesn't validate its inputs before deploying because it can't know what settings PgDog currently accepts. This can lead to configuration errors that cause production outages.

Our Kubernetes operator is written in Rust and is using the same [Serde](https://docs.rs/serde/latest/serde/)-serialized structs PgDog and the control plane do. This allows it to validate deployment configuration before applying it in production.

### Flexible deployment strategy

Helm, Terraform and other CI/CD tools have very specific ways they manage Kubernetes resources. This is done intentionally, so that engineers using those tools can maintain deployments they did not create with relative ease.

Our operator is using the Kubernetes API directly and can perform more advanced, and more importantly, automated actions, without engineers having to tweak or wrap Helm charts in custom deployment scripts.

### Automation

As we add more components to PgDog (e.g., [control plane](../../enterprise_edition/control_plane/index.md)), correctly deploying all components is becoming more involved. The operator can deploy multiple components, making sure they are correctly configured to work together.
