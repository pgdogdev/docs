---
icon: material/wrench
---

# Maintenance mode

Maintenance mode pauses queries from all clients so you can synchronize configuration changes across multiple instances of PgDog. This is useful if you're changing database topology, e.g., [sharding](../features/sharding/index.md) options.

## How it works

You can turn on maintenance mode by connecting to the [admin](index.md) database and running a command, or by using the [control plane](../enterprise_edition/control_plane/index.md):

=== "Admin database"

    ```
    MAINTENANCE ON;
    ```

=== "Control plane"

    !!! note "Enterprise edition"

        The control plane is an [Enterprise edition](../enterprise_edition/control_plane/index.md) feature.

    <center>
        <img src="/images/ee/maintenance_mode_dashboard.png" width="100%" alt="Control plane maintenance mode">
    </center>

Clients that are currently executing a transaction will be allowed to finish, while all others will be immediately paused. Pausing traffic has the effect of holding query requests inside PgDog's network buffer. To the client, this will seem like the proxy isn't responding.

!!! note "Application timeouts"

    Before enabling maintenance mode, make sure to set the application-level timeouts high enough as to avoid erroring out.

During maintenance mode, you can perform live configuration changes. The following flow is typical and, if performed quickly, won't cause errors or downtime:

1. Make changes to `pgdog.toml` and/or `users.toml`
2. Enable maintenance mode
3. Reload config on all instances of PgDog
4. Disable maintenance mode

## Crash recovery

!!! info "Enterprise edition"

    This feature is only available in the [Enterprise edition](../enterprise_edition/index.md) and requires operating the [control plane](../enterprise_edition/control_plane/index.md).

If a PgDog process restarts while in maintenance mode, e.g., because Kubernetes reschedules the pod, the maintenance mode is not preserved by default and clients connecting to the new PgDog instance will be allowed to execute queries.

To avoid this situation, the [Enterprise edition](../enterprise_edition/index.md) comes with a [control plane](../enterprise_edition/control_plane/index.md) which is able to save the current maintenance mode state and restore it on any PgDog process on its startup.

To enable this feature, you need to enable the [high availability](../enterprise_edition/control_plane/ha.md) feature and require that all PgDog processes connect to the control plane at startup:

=== "pgdog.toml"

    ```toml
    [control]
    endpoint = "http://control"
    token = "my-secret-token"
    required = true
    ```

=== "Helm chart"

    ```yaml
    control:
      endpoint: http://control
      token: my-secret-token
      required: true
    ```

Once enabled, maintenance mode state will be saved in the control plane's durable Raft log. If either the control plane or PgDog restarts during the maintenance window, its state will be restored from disk and replayed on all instances in the deployment.

## Turn off maintenance mode

Turning off maintenance mode and resuming all queries can be done with a query:

=== "Admin database"

    ```
    MAINTENANCE OFF;
    ```

=== "Control plane"

    <center>
        <img src="/images/ee/maintenance_mode_dashboard_disable.png" width="100%" alt="Control plane maintenance mode disable">
    </center>
