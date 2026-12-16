---
icon: material/power-plug
---

# Plugin settings

[Plugins](../../features/plugins/index.md) are dynamically loaded at PgDog startup. These settings control which plugins are loaded.

Plugins are a TOML list, so for each plugin you want to enable, add a `[[plugins]]` entry to `pgdog.toml`. For example:

=== "pgdog.toml"

    ```toml
    [[plugins]]
    name = "bob_router"

    [[plugins]]
    name = "alice_router"
    ```

=== "Helm chart"

    ```yaml
    plugins:
      - name: bob_router
      - name: alice_router
    ```

!!! note "Restart required"

    Plugins can only be loaded at PgDog startup. They cannot be changed after
    the process is running.

### **`name`**

Name of the plugin to load. This is used by PgDog to look up the shared library object in [`LD_LIBRARY_PATH`](https://tldp.org/HOWTO/Program-Library-HOWTO/shared-libraries.html). For example, if your plugin
name is `router`, PgDog will look for `librouter.so` on Linux, `librouter.dll` on Windows, and `librouter.dylib` on Mac OS.

Additionally, you can pass the relative or absolute path to the shared library itself:

=== "pgdog.toml"

    ```toml
    [[plugins]]
    name = "/opt/plugins/librouter.so"
    ```

=== "Helm chart"

    ```yaml
    plugins:
      - name: /opt/plugins/librouter.so
    ```

Make sure the user running PgDog has read & execute permissions on the library.

### **`config`**

Optional path to the plugin's configuration file. Plugins can use any configuration formats they wish and are responsible for deserializing it, for example:

```toml
[[plugins]]
name = "alice_router"
config = "/etc/pgdog/alice_router.toml"
```

The [Helm chart](../../installation.md#kubernetes) can generate plugin configuration files, and place them in the correct directory, from the chart `values.yaml`, for example:

```yaml title="values.yaml"
plugins:
  - name: pgdog_primary_only_tables
    config: |
      [[tables]]
      name = "sessions"
```
