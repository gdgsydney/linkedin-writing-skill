#!/usr/bin/env python3
"""Structure checks for the gdg-linkedin-post-writer skill.

Fast, free and deterministic. Run before every commit that touches the skill:

    .venv/bin/python tests/check_structure.py
"""

import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "gdg-linkedin-post-writer"
SKILL = SKILL_DIR / "SKILL.md"
CHANGELOG = ROOT / "CHANGELOG.md"
README = ROOT / "README.md"

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")

failures = []


def check(ok, message):
    print(("PASS  " if ok else "FAIL  ") + message)
    if not ok:
        failures.append(message)


def split_frontmatter(text):
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not match:
        return None, text
    return match.group(1), match.group(2)


def repo_slug():
    """owner/repo from the origin remote, or None if there isn't one."""
    try:
        url = subprocess.run(
            ["git", "-C", str(ROOT), "remote", "get-url", "origin"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    match = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    return match.group(1) if match else None


def main():
    text = SKILL.read_text(encoding="utf-8")
    raw_frontmatter, body = split_frontmatter(text)
    check(raw_frontmatter is not None, "SKILL.md starts with a --- frontmatter block")
    if raw_frontmatter is None:
        return

    # Strict parse: other agents reject frontmatter that only lenient parsers accept.
    try:
        frontmatter = yaml.safe_load(raw_frontmatter)
        parsed = isinstance(frontmatter, dict)
    except yaml.YAMLError as error:
        frontmatter, parsed = {}, False
        print(f"      {error}")
    check(parsed, "frontmatter parses as strict YAML")
    if not parsed:
        return

    # Agent Skills spec (agentskills.io/specification)
    name = frontmatter.get("name")
    check(isinstance(name, str) and 1 <= len(name) <= 64 and bool(NAME_RE.match(name)),
          "name is 1-64 chars of lowercase letters, digits and single hyphens")
    check(name == SKILL_DIR.name, f"name matches its folder ({SKILL_DIR.name})")

    description = frontmatter.get("description")
    check(isinstance(description, str) and 1 <= len(description) <= 1024,
          "description is a 1-1024 char string")

    metadata = frontmatter.get("metadata") or {}
    check(isinstance(metadata, dict) and all(isinstance(v, str) for v in metadata.values()),
          "metadata is a map of string values")

    # Versioning (see AGENTS.md)
    version = metadata.get("version") if isinstance(metadata, dict) else None
    check(isinstance(version, str) and bool(SEMVER_RE.match(version)),
          f"metadata.version is a quoted X.Y.Z string (got {version!r})")

    changelog_versions = re.findall(r"^## (\d+\.\d+\.\d+)", CHANGELOG.read_text(encoding="utf-8"), re.M)
    check(bool(changelog_versions) and changelog_versions[0] == version,
          f"top CHANGELOG entry matches metadata.version "
          f"({changelog_versions[0] if changelog_versions else 'none'} vs {version})")

    # Portability and the skill's own style rules
    check("claude" not in body.lower(), "skill body doesn't mention Claude (keeps it tool-agnostic)")
    check("—" not in text, "SKILL.md has no em dashes (its own rule)")

    # examples.md is the user's own file: shipping one would overwrite theirs on update
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--", str(SKILL_DIR / "examples.md")],
        capture_output=True, text=True,
    ).stdout.strip()
    check(not tracked, "examples.md isn't tracked in git (it's the user's file)")

    # The update check and README must point at this repo
    slug = repo_slug()
    if slug:
        api_url = f"https://api.github.com/repos/{slug}/releases/latest"
        check(api_url in body, f"update check URL points at this repo ({api_url})")
        check(f"github.com/{slug}" in README.read_text(encoding="utf-8"),
              f"README links to this repo ({slug})")
    else:
        print("SKIP  repo URL checks (no GitHub origin remote)")


if __name__ == "__main__":
    main()
    print()
    if failures:
        print(f"{len(failures)} check(s) failed.")
        sys.exit(1)
    print("All structure checks passed.")
