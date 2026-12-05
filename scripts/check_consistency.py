#!/usr/bin/env python3
"""Check plugin manifests, skill frontmatter, and README skill table."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PLUGIN_JSON_FILES = [
    ROOT / "plugins/kaizen/plugin.json",
    ROOT / "plugins/kaizen/.claude-plugin/plugin.json",
    ROOT / "plugins/kaizen/.codex-plugin/plugin.json",
]

SKILLS_DIR = ROOT / "plugins/kaizen/skills"
README = ROOT / "README.md"
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---", re.DOTALL)
NAME_RE = re.compile(r"^name:\s*(\S+)\s*$", re.MULTILINE)
DESC_RE = re.compile(r"^description:\s*\S", re.MULTILINE)
TABLE_SKILL_RE = re.compile(r"^\|\s*`([A-Za-z0-9._-]+)`\s*\|", re.MULTILINE)


def error(message: str, fix: str) -> str:
    return f"{message} Fix: {fix}"


def check_json_parses() -> list[str]:
    errors: list[str] = []
    for path in sorted(ROOT.rglob("*.json")):
        if ".git" in path.parts:
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            rel = path.relative_to(ROOT)
            errors.append(
                error(
                    f"{rel} is not valid JSON ({exc}).",
                    f"repair the JSON in {rel} so it parses.",
                )
            )
    return errors


def check_plugin_versions() -> list[str]:
    errors: list[str] = []
    versions: dict[str, object] = {}
    for path in PLUGIN_JSON_FILES:
        rel = path.relative_to(ROOT)
        if not path.is_file():
            errors.append(
                error(
                    f"Missing {rel}.",
                    f"add {rel} with the same version as the other plugin.json files.",
                )
            )
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            # Already reported by check_json_parses.
            continue
        if "version" not in data:
            errors.append(
                error(
                    f"{rel} has no version field.",
                    f"set version in {rel} to match the other plugin.json files.",
                )
            )
            continue
        versions[str(rel)] = data["version"]
    unique = set(versions.values())
    if len(unique) > 1:
        found = ", ".join(f"{path}={version}" for path, version in versions.items())
        errors.append(
            error(
                f"plugin.json versions do not match ({found}).",
                "set version in all three plugin.json files "
                "(plugins/kaizen/plugin.json, plugins/kaizen/.claude-plugin/plugin.json, "
                "and plugins/kaizen/.codex-plugin/plugin.json) to the same value.",
            )
        )
    return errors


def parse_frontmatter(text: str) -> str | None:
    match = FRONTMATTER_RE.search(text)
    return match.group(1) if match else None


def check_skills() -> list[str]:
    errors: list[str] = []
    if not SKILLS_DIR.is_dir():
        return [
            error(
                f"Missing skills directory {SKILLS_DIR.relative_to(ROOT)}.",
                f"add skill directories under {SKILLS_DIR.relative_to(ROOT)}.",
            )
        ]
    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))
    if not skill_dirs:
        errors.append(
            error(
                f"No skill directories in {SKILLS_DIR.relative_to(ROOT)}.",
                f"add at least one skill directory with a SKILL.md under {SKILLS_DIR.relative_to(ROOT)}.",
            )
        )
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        rel = skill_md.relative_to(ROOT)
        if not skill_md.is_file():
            errors.append(
                error(
                    f"Missing {rel}.",
                    f"add {rel} with name and description frontmatter, and set name to '{skill_dir.name}'.",
                )
            )
            continue
        text = skill_md.read_text(encoding="utf-8")
        frontmatter = parse_frontmatter(text)
        if frontmatter is None:
            errors.append(
                error(
                    f"{rel} has no YAML frontmatter.",
                    f"add a frontmatter block at the top of {rel} with name and description fields.",
                )
            )
            continue
        name_match = NAME_RE.search(frontmatter)
        has_description = DESC_RE.search(frontmatter) is not None
        if name_match is None or not has_description:
            missing = []
            if name_match is None:
                missing.append("name")
            if not has_description:
                missing.append("description")
            errors.append(
                error(
                    f"{rel} frontmatter is missing {' and '.join(missing)}.",
                    f"add {' and '.join(missing)} to the frontmatter in {rel}"
                    + (f", and set name to '{skill_dir.name}'" if name_match is None else "")
                    + ".",
                )
            )
            continue
        name = name_match.group(1)
        if name != skill_dir.name:
            errors.append(
                error(
                    f"{rel} frontmatter name '{name}' does not match directory '{skill_dir.name}'.",
                    f"set name in {rel} to '{skill_dir.name}', or rename the directory to match the name field.",
                )
            )
    return errors


def check_readme_skill_table() -> list[str]:
    errors: list[str] = []
    if not README.is_file():
        return [error("Missing README.md.", "add README.md with a skill table whose names match skill directories.")]
    names = TABLE_SKILL_RE.findall(README.read_text(encoding="utf-8"))
    if not names:
        return [
            error(
                "README.md skill table lists no skill names.",
                "list each skill in the README table as `| `skill-name` | ... |` "
                "using names that exist under plugins/kaizen/skills.",
            )
        ]
    for name in names:
        skill_dir = SKILLS_DIR / name
        if not skill_dir.is_dir():
            errors.append(
                error(
                    f"README skill table lists `{name}`, but plugins/kaizen/skills/{name} is missing.",
                    f"add plugins/kaizen/skills/{name}/ or remove `{name}` from the README skill table.",
                )
            )
    return errors


def main() -> int:
    errors = (
        check_json_parses()
        + check_plugin_versions()
        + check_skills()
        + check_readme_skill_table()
    )
    if errors:
        print("Consistency checks failed:")
        for item in errors:
            print(f"- {item}")
        return 1
    print("Consistency checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
