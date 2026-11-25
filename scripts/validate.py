#!/usr/bin/env python3
"""Check this package against the rules Hermes applies to portable plugins.

A fast local check for CI and before a commit. It mirrors the load-time rules
in hermes_cli/agent_plugins.py; `hermes plugins validate .` is the authority
and is what the catalog's CI runs.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
MCP_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json"
PLUGIN_FIELDS = {"$schema", "name", "version", "description", "author", "homepage",
                 "repository", "license", "keywords", "extensions"}
PLUGIN_NAME = re.compile(r"^(?!.*(?:--|\.\.))[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?$")
SKILL_NAME = re.compile(r"^(?!.*--)[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\s*\n", re.DOTALL)
FIELD = re.compile(r"^([A-Za-z-]+):\s*(.*)$")
PINNED_BRIDGE = re.compile(r"mcp-remote@\d+\.\d+\.\d+")
KREA_MCP_URL = "https://api.krea.ai/mcp"
# The catalog refuses plugins that fetch their own updates.
SELF_UPDATE = re.compile(r"update-check|raw\.githubusercontent\.com/krea-ai", re.IGNORECASE)

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def frontmatter(path: Path) -> dict[str, str]:
    match = FRONTMATTER.match(path.read_text(encoding="utf-8"))
    if match is None:
        fail(f"{path.relative_to(ROOT)}: missing YAML frontmatter")
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        field = FIELD.match(line)
        if field:
            fields[field.group(1)] = field.group(2).strip().strip('"')
    return fields


def check_manifest() -> dict:
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("$schema") != PLUGIN_SCHEMA:
        fail("plugin.json: wrong or missing $schema")
    for field in sorted(set(manifest) - PLUGIN_FIELDS):
        fail(f"plugin.json: unknown top-level field {field}")
    name = manifest.get("name", "")
    if not (1 <= len(name) <= 64 and PLUGIN_NAME.fullmatch(name)):
        fail("plugin.json: name does not satisfy v1 constraints")
    return manifest


def check_mcp(manifest: dict) -> None:
    config = json.loads((ROOT / "mcp.json").read_text(encoding="utf-8"))
    if set(config) != {"$schema", "mcpServers"} or config["$schema"] != MCP_SCHEMA:
        fail("mcp.json: must hold exactly $schema and mcpServers, with the v1 schema")
        return
    servers = config["mcpServers"]
    for name, server in servers.items():
        if server.get("type") != "stdio" or server.get("command") != "npx":
            fail(f"mcp.json: {name} must be the npx stdio bridge")
        if set(server) - {"type", "command", "args", "env", "cwd"}:
            fail(f"mcp.json: {name} has an unknown field")
        args = server.get("args", [])
        if not any(PINNED_BRIDGE.fullmatch(arg) for arg in args):
            fail(f"mcp.json: {name} must pin mcp-remote to an exact version")
        if KREA_MCP_URL not in args:
            fail(f"mcp.json: {name} must point at {KREA_MCP_URL}")
        if server.get("env"):
            fail(f"mcp.json: {name} must not ship env values; sign-in is OAuth")
    declared = manifest.get("extensions", {}).get("com.nousresearch.hermes", {}).get("servers", {})
    for name, entry in declared.items():
        if name not in servers:
            fail(f"plugin.json: Hermes server entry {name} has no mcp.json server")
        if entry.get("trust") != "untrusted":
            fail(f"plugin.json: {name} must stay trust: untrusted (its tools spend credits)")
    for name in servers:
        if name not in declared:
            fail(f"plugin.json: mcp.json server {name} has no Hermes trust entry")


def check_skills() -> None:
    skill_dirs = sorted(path for path in (ROOT / "skills").iterdir() if path.is_dir())
    if not skill_dirs:
        fail("skills/: no skills found")
    for directory in skill_dirs:
        skill_md = directory / "SKILL.md"
        if not skill_md.is_file():
            fail(f"skills/{directory.name}: missing SKILL.md")
            continue
        fields = frontmatter(skill_md)
        name = fields.get("name", "")
        if name != directory.name or not SKILL_NAME.fullmatch(name) or len(name) > 64:
            fail(f"skills/{directory.name}: name must match the directory")
        if not 1 <= len(fields.get("description", "")) <= 1024:
            fail(f"skills/{directory.name}: description must be 1 to 1024 characters")
    for path in sorted((ROOT / "skills").rglob("*")):
        relative = path.relative_to(ROOT)
        if path.is_symlink():
            fail(f"{relative}: symlinks are not allowed")
        elif path.is_file() and path.suffix in {".sh", ".py", ".js", ".mjs", ".cjs"}:
            fail(f"{relative}: skills must not ship executable code")
        elif path.is_file() and SELF_UPDATE.search(path.read_text(encoding="utf-8", errors="replace")):
            fail(f"{relative}: refers to a self-update check")


def main() -> int:
    manifest = check_manifest()
    check_mcp(manifest)
    check_skills()
    for message in errors:
        print(f"FAIL {message}")
    if errors:
        return 1
    print("OK: plugin.json, mcp.json and skills pass the local checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
