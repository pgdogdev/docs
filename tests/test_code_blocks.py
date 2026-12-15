#!/usr/bin/env python3

import glob
import os
import re
import subprocess
import sys
import tempfile

import pglast

# Match fenced code blocks, including those nested inside mkdocs-material
# `===` content tabs (which indent the fence by 4+ spaces). The leading
# indentation is captured so it can be stripped from each code line, and the
# closing fence must match both the indent and the opening fence marker.
pattern = re.compile(
    r'(?ms)^(?P<indent>[ \t]*)(?P<fence>`{3,}|~{3,})(?P<info>[^\n]*)\r?\n'
    r'(?P<code>.*?)'
    r'^(?P=indent)(?P=fence)[ \t]*\r?$'
)

replication = [
    "CREATE_REPLICATION_SLOT",
    "START_REPLICATION",
]

PGDOG_IMAGE = "ghcr.io/pgdogdev/pgdog-enterprise:main-ent"
CONTROL_IMAGE = "ghcr.io/pgdogdev/pgdog-enterprise/control:main-ent"
OPERATOR_IMAGE = "ghcr.io/pgdogdev/pgdog-enterprise/operator:main-ent"


def verify():
    for file in glob.glob("docs/**/*.md", recursive=True):
        with open(file, "r") as f:
            content = f.read()
        print(f"Checking {file}")
        for m in pattern.finditer(content):
            info = m.group("info").strip().lower()
            indent = m.group("indent")
            code = m.group("code")
            original = code
            if indent:
                # Dedent the code body so configcheck/pglast see clean text.
                stripped_lines = []
                for line in code.splitlines(keepends=True):
                    if line.startswith(indent):
                        stripped_lines.append(line[len(indent):])
                    else:
                        stripped_lines.append(line)
                code = "".join(stripped_lines)

            if re.match(r"toml(?:\s|$)", info):
                title = re.search(r"""\s+title=["']([^"']+)["']""", info)
                title = title.group(1) if title else None
                if file.startswith("docs/cloud/kube-operator/"):
                    check_operator_toml(file, code, title)
                else:
                    config_file = title if title in ("pgdog.toml", "users.toml", "control.toml") else None
                    check_toml(file, code, config_file)
            elif re.match(r"yaml(?:\s|$)", info) and file.startswith("docs/cloud/kube-operator/"):
                title = re.search(r"""\s+title=["']([^"']+)["']""", info)
                title = title.group(1) if title else None
                check_operator_yaml(file, code, title)
            elif info == "postgresql":
                try:
                    pglast.parser.parse_sql(code)
                except Exception as e:
                    found = False
                    for cmd in replication:
                        if cmd in code:
                            found = True
                    if not found:
                        print(f"Error in {file}:")
                        print(original)
                        raise e


def check_toml(file, content, config_file):
    if file == "docs/enterprise_edition/mcp.md":
        return
    if config_file is None:
        if file.startswith("docs/enterprise_edition/control_plane/"):
            config_file = "control.toml"
        elif "[[users]]" in content:
            config_file = "users.toml"
        elif "[lib]" in content:
            return
        else:
            config_file = "pgdog.toml"

    if config_file == "control.toml":
        command = [
            CONTROL_IMAGE, "/usr/local/bin/control2", "configcheck", "--config", "/config.toml"
        ]
    else:
        arg = "--users" if config_file == "users.toml" else "--config"
        command = [PGDOG_IMAGE, "/usr/local/bin/pgdog", arg, "/config.toml", "configcheck"]

    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as tmp:
        tmp.write(content)
        tmp.flush()
        mount = f"{tmp.name}:/config.toml:ro"
        result = subprocess.run(["docker", "run", "--rm", "-v", mount, *command])
    if result.returncode != 0:
        sys.exit(f"Configcheck failed in {file}:\n{content}")


def check_operator_toml(file, content, title):
    if title == "operator.toml" or file.endswith("/configuration.md"):
        check_operator_command(file, content, "")
    elif title == "pgdog.toml" or "[[databases]]" in content:
        check_toml(file, content, "pgdog.toml")
    elif title == "users.toml" or "[[users]]" in content:
        check_toml(file, content, "users.toml")
    else:
        check_operator_command(file, 'cluster_name = "docs"\n', content)


def check_operator_yaml(file, content, title):
    if title == "operator.yaml" or file.endswith("/configuration.md"):
        check_operator_command(file, content, "", ".yaml")
    elif content.lstrip().startswith("apiVersion:"):
        # Kubernetes manifests, e.g. Secret examples.
        return
    else:
        check_operator_command(file, 'cluster_name: "docs"\n', content, ".yaml")


def check_operator_command(file, operator_config, deployment_config, suffix=".toml"):
    with tempfile.NamedTemporaryFile(mode="w", suffix=suffix) as operator_tmp, \
            tempfile.NamedTemporaryFile(mode="w", suffix=suffix) as deployment_tmp:
        operator_tmp.write(operator_config)
        operator_tmp.flush()
        deployment_tmp.write(deployment_config)
        deployment_tmp.flush()
        os.chmod(operator_tmp.name, 0o644)
        os.chmod(deployment_tmp.name, 0o644)
        operator_path = f"/operator{suffix}"
        deployment_path = f"/deployment{suffix}"
        command = [
            OPERATOR_IMAGE,
            "--config", operator_path,
            "configcheck",
            "--config", deployment_path,
        ]
        mounts = [
            "-v", f"{operator_tmp.name}:{operator_path}:ro",
            "-v", f"{deployment_tmp.name}:{deployment_path}:ro",
        ]
        result = subprocess.run(["docker", "run", "--rm", *mounts, *command])
    if result.returncode != 0:
        sys.exit(f"Configcheck failed in {file}:\n{deployment_config}")


if __name__ == "__main__":
    verify()
