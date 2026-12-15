---
icon: material/key
---

# Deployment secrets

PgDog and control plane deployments require multiple secrets to run, e.g., database passwords, OAuth secret key, TLS certificates, etc.

The Kubernetes operator can retrieve these secrets from external storage and store them in Kubernetes Secrets used by PgDog at runtime. This makes the operator GitOps-friendly: the configuration can be stored in version control, with references to secrets stored in AWS Secrets Manager or a Kubernetes Secret.

## How it works

To enable external secrets storage, pick a storage backend and configure it in the deployment configuration as follows:

=== "AWS Secrets Manager"

    ```yaml title="deployment.yaml"
    secrets:
      provider: aws
      secret_id: arn:aws:secretsmanager:us-west-2:123456789012:secret:pgdog
    ```

=== "Kubernetes Secret"

    ```yaml title="deployment.yaml"
    secrets:
      provider: kubernetes
      name: pgdog-secrets
      namespace: staging
    ```

### Reference a secret

To reference a secret and have the operator load it at runtime, you can use shell parameter expansion syntax, for example:

```yaml
deployments:
  - name: pgdog
    namespace: staging
    config:
      users:
        users:
          - name: postgres
            database: prod
            password: "${POSTGRES_USER_PASSWORD}"
        admin:
          password: "${PGDOG_ADMIN_PASSWORD}"
```

The reference must start with `${` and finish with `}`, with the secret name in between. The secret is retrieved directly from the external backend, so the name of the secret must match its reference.

For example:

=== "AWS Secrets Manager"

    ```json title="secret-value.json"
    {
      "POSTGRES_USER_PASSWORD": "super-secret-password",
      "PGDOG_ADMIN_PASSWORD": "admin1234"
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
      PGDOG_ADMIN_PASSWORD: admin1234
    ```

### External configuration

Secret values are automatically injected into `pgdog.toml` and `users.toml` files configured via external file references, for example:

=== "deployment.yaml"

    ```yaml
    deployments:
      - name: pgdog
        namespace: staging
        config:
          config_path: pgdog.toml
          users_path: users.toml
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
      "POSTGRES_USER_PASSWORD": "another-secret"
    }
    ```

## Security

The secret values are loaded at operator runtime and are only stored in memory for the duration of the operation. They are never cached or stored on disk.

Both PgDog and the control plane use Kubernetes Secrets to store their respective configuration files, so secrets are always stored using a secure medium.
