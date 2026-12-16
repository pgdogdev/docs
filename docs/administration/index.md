---
icon: material/monitor-dashboard
---

# Administration overview

PgDog keeps track of clients, servers, connection pools, and more. It provides real time statistics on its internal operations for system administrators to keep track of and integrate with monitoring tools, like Prometheus or Datadog.

Just like PgBouncer, PgDog has a special admin database to which clients can connect and run custom SQL commands,
to get statistics or to make PgDog perform an action, e.g., reload its configuration.

The [Enterprise edition](../enterprise_edition/index.md) also comes with a [control plane](../enterprise_edition/control_plane/index.md) that allows you to administer multiple PgDog processes simultaneously, e.g., horizontally scaled Kubernetes deployments.

## Admin database

The admin database name is [configurable](../configuration/pgdog.toml/admin.md). By default, the database is called `admin`. It supports several commands, documented [here](database.md).

## Control plane

The control plane is documented [here](../enterprise_edition/control_plane/index.md). It's a standalone application, deployed alongside PgDog processes, which can be configured to connect to it at startup.

## Shutting down PgDog

When you need to shutdown PgDog, e.g. to deploy a new version, you can do so gracefully by issuing `SIGINT` (e.g. Ctrl-C), or `SIGTERM`, to the `pgdog` process.
PgDog will stop listening for new connections and give connected clients a [configurable](../configuration/pgdog.toml/general.md#shutdown_timeout) amount of time to finish their transactions and disconnect.

### Graceful shutdown

PgDog is a stateful proxy and shutting it down generally breaks client connections, which can cause application-side errors. However, it's possible to orchestrate the shutdown procedure in such a way as to avoid client-facing issues.

You can read more about it in the [Upgrading PgDog](../user_guides/upgrading-pgdog.md) guide.

##### Example

```bash
$ pkill pgdog -SIGINT
```
