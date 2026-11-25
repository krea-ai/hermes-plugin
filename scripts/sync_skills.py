#!/usr/bin/env python3
"""Vendor Krea's skills from krea-ai/skills at the commit pinned in SKILLS_SOURCE.

The catalog pins this repository to one reviewed commit, so the skills are
committed here instead of being fetched at install time. Run this script to
move to a newer skills commit, review the diff, and commit the result.

    python3 scripts/sync_skills.py            # re-vendor at the pinned commit
    python3 scripts/sync_skills.py <sha>      # pin a new commit, then vendor
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/krea-ai/skills"
SKILLS = ("krea-generate", "krea-marketing", "krea-motion")
ROOT = Path(__file__).resolve().parents[1]
PIN_FILE = ROOT / "SKILLS_SOURCE"
DEST = ROOT / "skills"

# A catalog install only moves through a reviewed pin, so upstream's own
# version check (script and the paragraph that runs it) is dropped.
UPDATE_CHECK = re.compile(
    r"Before the first generation in a session, optionally run the passive update check.*?"
    r"otherwise stay quiet\.\n\n",
    re.DOTALL,
)
SHA = re.compile(r"^[0-9a-f]{40}$")


def run(*args: str, cwd: Path) -> None:
    subprocess.run(args, cwd=cwd, check=True)


def main() -> int:
    sha = sys.argv[1] if len(sys.argv) > 1 else PIN_FILE.read_text().split()[0]
    if not SHA.fullmatch(sha):
        print(f"expected a full 40-character commit sha, got {sha!r}", file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory(prefix="krea-skills-") as tmp:
        source = Path(tmp)
        run("git", "init", "-q", cwd=source)
        run("git", "fetch", "-q", "--depth", "1", REPO_URL, sha, cwd=source)
        run("git", "checkout", "-q", "FETCH_HEAD", cwd=source)

        for name in SKILLS:
            target = DEST / name
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(source / name, target)
            shutil.rmtree(target / "scripts", ignore_errors=True)

    skill_md = DEST / "krea-generate" / "SKILL.md"
    text, removed = UPDATE_CHECK.subn("", skill_md.read_text(encoding="utf-8"))
    if removed != 1:
        print("krea-generate/SKILL.md: update-check paragraph not found; review upstream",
              file=sys.stderr)
        return 1
    skill_md.write_text(text, encoding="utf-8")

    PIN_FILE.write_text(f"{sha}\n{REPO_URL}\n")
    print(f"Vendored {', '.join(SKILLS)} at {sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
