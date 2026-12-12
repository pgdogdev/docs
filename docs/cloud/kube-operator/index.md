---
icon: material/kubernetes
---

# Kubernetes operator

!!! note "New and experimental"

    The Kubernetes operator is new, experimental and unfinished. We build everything in the open, so we are making it available today, but please don't use it in production yet.

To make PgDog on-prem deployments easier, we built our own Kubernetes operator which controls the entire lifecycle of [PgDog](../../index.md) and its [control plane](../../enterprise_edition/control_plane/index.md) deployments.

It's distributed as a Docker image and a [Helm chart](https://github.com/pgdogdev/helm-operator):

```bash
docker run ghcr.io/pgdogdev/pgdog-enterprise/operator:main-ent
```

## How it works

The operator is an application that talks to Kubernetes directly using its API. It can create and update PgDog and control plane deployments directly, without using Helm charts or other CI/CD tools, e.g., FluxCD.

Just like PgDog itself, the Kube operator is configured with TOML. Both PgDog and the control plane can be deployed using a single configuration file and the operator will make sure the configuration for both is correct.

### Example

A simple PgDog-only deployment configured with the operator looks as follows:

```toml title="config.toml"
[[deployments]]
namespace = "staging"

[deployments.workload]
name = "pgdog"
```

This configuration will create the following resources:

| Resource     | Description                                                                                               |
| ------------ | --------------------------------------------------------------------------------------------------------- |
| `Deployment` | Kubernetes deployment with the latest [PgDog Enterprise](../../enterprise_edition/index.md) Docker image. |
| `Service`    | Kubernetes service applications will use to connect to PgDog.                                             |
| `Secret`     | A Kubernetes secret that contains `pgdog.toml`, `users.toml`, and TLS certificates.                       |
