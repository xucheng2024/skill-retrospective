#!/usr/bin/env python3
"""Conservatively assess whether completed work merits reusable automation."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def _words(text: str) -> set[str]:
    return {
        word
        for word in re.findall(r"[a-z0-9][a-z0-9_-]{2,}", text.lower())
        if word not in {
            "and", "callers", "command", "commands", "entry", "for", "from",
            "repeated", "script", "scripts", "task", "the", "this", "updated", "with",
        }
    }


def _skill_catalog(directory: Path, scope: str) -> list[dict[str, str]]:
    if not directory.is_dir():
        return []
    skills: list[dict[str, str]] = []
    for skill_file in directory.glob("*/SKILL.md"):
        text = skill_file.read_text(encoding="utf-8", errors="replace")
        header = text.split("---", 2)[1] if text.startswith("---") and text.count("---") >= 2 else ""
        name = re.search(r"^name:\s*(.+)$", header, re.MULTILINE)
        description = re.search(r"^description:\s*(.+)$", header, re.MULTILINE)
        skills.append({
            "scope": scope,
            "name": (name.group(1).strip().strip('"') if name else skill_file.parent.name),
            "description": (description.group(1).strip().strip('"') if description else ""),
            "path": str(skill_file),
        })
    return skills


def _changed_paths(root: Path) -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(root), "status", "--short"],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode:
        return []
    return [line[3:] for line in result.stdout.splitlines() if len(line) > 3]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--task", required=True, help="Confirmed completed-task summary.")
    parser.add_argument("--repeated-evidence", type=int, default=1)
    parser.add_argument("--global-skills", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--project-skills", type=Path, help="Defaults to <root>/.codex/skills.")
    args = parser.parse_args()
    if args.repeated_evidence < 1:
        parser.error("--repeated-evidence must be positive")

    root = args.root.resolve()
    project_skills = (args.project_skills or root / ".codex" / "skills").resolve()
    terms = _words(args.task)
    catalog = _skill_catalog(args.global_skills.resolve(), "global") + _skill_catalog(project_skills, "project")
    matches = [
        skill for skill in catalog
        if (_words(skill["name"]) & terms)
        or len(_words(skill["description"]) & terms) >= 3
    ]
    changed_paths = _changed_paths(root)
    script_related = any("script" in path.lower() for path in changed_paths)

    if matches:
        decision = "optimize-existing"
        reason = "task vocabulary matches an existing skill"
    elif args.repeated_evidence < 2:
        decision = "skip"
        reason = "a new reusable capability requires at least two independent occurrences"
    elif root.is_dir() and (project_skills.is_dir() or changed_paths):
        decision = "propose-script" if script_related else "propose-project-skill"
        reason = "repeated evidence is repository-specific"
    else:
        decision = "propose-global-skill"
        reason = "repeated evidence has no repository-specific anchor"

    print(json.dumps({
        "decision": decision,
        "reason": reason,
        "task": args.task,
        "repeated_evidence": args.repeated_evidence,
        "root": str(root),
        "changed_paths": changed_paths[:20],
        "matching_skills": matches[:5],
        "next_step": "ask_for_approval_before_writing" if decision != "skip" else "continue_without_skill_changes",
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
