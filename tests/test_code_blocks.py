#!/usr/bin/env python3

import glob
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
                check_toml(file, code)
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


def check_toml(file, content):
    if file == "docs/enterprise_edition/mcp.md":
        return
    if file.startswith("docs/enterprise_edition/control_plane/"):
        command = [
            CONTROL_IMAGE, "/usr/local/bin/control2", "configcheck", "--config", "/config.toml"
        ]
    else:
        if "[[users]]" in content:
            arg = "--users"
        elif "[lib]" in content:
            return
        else:
            arg = "--config"
        command = [PGDOG_IMAGE, "/usr/local/bin/pgdog", arg, "/config.toml", "configcheck"]

    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml") as tmp:
        tmp.write(content)
        tmp.flush()
        mount = f"{tmp.name}:/config.toml:ro"
        result = subprocess.run(["docker", "run", "--rm", "-v", mount, *command])
    if result.returncode != 0:
        sys.exit(f"Configcheck failed in {file}:\n{content}")


if __name__ == "__main__":
    verify()
