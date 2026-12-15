---
icon: material/swap-horizontal
---

# Blue/Green deployments

!!! note "New and experimental"

    This feature is new, experimental and incomplete. Don't use it in production yet.

The client/server protocol used by Postgres is stateful and the rolling update strategy used by our [Helm chart](../../installation.md#kubernetes), typically, causes short periods of downtime and application errors by breaking client connections.

Blue/green deployment strategy allows deploying new versions of PgDog and its control plane by creating a separate deployment, and gracefully move application traffic without breaking client connections.

## How it works

<center style="margin: 1rem 0">
  <img src="/images/ee/operator_blue_green.png" width="95%" alt="Operator blue/green deployment" class="theme-aware-image" />
  <p><i>Blue/green deployments architecture</i></p>
</center>

PgDog deployments using blue/green are deployed in front of a dedicated Kubernetes Service. During the switchover between blue and green, the pod selectors of that Service are updated to point to the active deployment.

This causes all _new_ application connections to start using the new deployment. As applications naturally close and re-create database connections, more connections are sent to the new deployment, while the old deployment is slowly drained.

Once the old deployment is completely idle, the operator will scale it down and remove it, freeing cluster resources.

##### Example

```yaml title="deployment.yaml"
deployments:
  - name: pgdog-green
    namespace: pgdog-prod

    # [...deployment configuration...]

  - name: pgdog-blue
    namespace: pgdog-prod

    # [... deployment configuration...]

groups:
  - name: pgdog
    namespace: pgdog-prod
    active:
      name: pgdog-green
      namespace: pgdog-prod
    inactive:
      name: pgdog-blue
      namespace: pgdog-prod
```
