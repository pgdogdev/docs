---
icon: material/key
---

# Deployment secrets

PgDog and control plane deployments require multiple secrets to run, e.g., database passwords, OAuth secret key, TLS certificates, etc.

The Kubernetes operator can retrieve these secrets from an external storage and store them in Kubernetes Secrets used by PgDog at runtime. This makes the operator GitOps-friendly: the configuration can be stored in version control, with references to secrets stored in AWS Secrets Manager or a Kubernetes Secret.

## How it works

To enable external secrets storage, pick a storage backend and configure it in the deployment configuration as follows:

=== "AWS Secrets Manager"

    ```toml title="deployment.toml"
    [secrets]
    provider = "aws"
    secret_id = "arn:aws:secretsmanager:us-west-2:123456789012:secret:pgdog"
    ```

=== "Kubernetes Secret"

    ```toml title="deployment.toml"
    [secrets]
    provider = "kubernetes"
    name = "pgdog-secrets"
    namespace = "staging"
    ```

### Reference a secret

To reference a secret and have the operator load it at runtime, you can use shell parameter expansion syntax, for example:

```toml
[[deployments]]
name = "pgdog"
namespace = "staging"

[[deployments.config.users.users]]
name = "postgres"
database = "prod"
password = "${POSTGRES_USER_PASSWORD}"
```

The reference must start with `${` and finish with `}`, with the secret name in between. The secret is retrieved directly from the external backend, so the name of the secret must match its reference.

For example:

=== "AWS Secrets Manager"

    ```json title="secret-value.json"
    {
      "POSTGRES_USER_PASSWORD": "super-secret-password"
    }
    ```

=== "Kubernetes Secret"

    ```yaml title="secret.yaml"
    apiVersion: v1
    kind: Secret
    metadata:
      name: pgdog-secrets
      namespace: staging
    stringData:
      POSTGRES_USER_PASSWORD: super-secret-password
    ```

### External configuration

Secret values are automatically injected in `pgdog.toml` and `users.toml` files configured via external file references, for example:

=== "deployment.toml"

    ```toml
    [[deployments]]
    name = "pgdog"
    namespace = "staging"

    [deployments.config]
    config_path = "pgdog.toml"
    users_path = "users.toml"
    ```

=== "pgdog.toml"

    ```toml
    [[databases]]
    name = "prod"
    host = "10.0.0.0"
    server_password = "${PROD_SERVER_PASSWORD}"
    ```

=== "users.toml"

    ```toml
    [[users]]
    name = "postgres"
    database = "prod"
    password = "${POSTGRES_USER_PASSWORD}"
    ```

=== "AWS Secrets Manager"

    ```json
    {
      "PROD_SERVER_PASSWORD": "super-secret-password",
      "POSTGRES_USER_PASSWORD": "anothoer-secret"
    }
    ```

## Security

The secrets values are loaded at operator runtime and are only stored in memory for the duration of the operation. They are never cached or stored on disk.

Both PgDog and the control plane use Kubernetes Secrets to store their respective configuration files, so secrets are always stored using a secure medium.
