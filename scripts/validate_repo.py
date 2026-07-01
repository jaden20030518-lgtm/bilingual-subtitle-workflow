#!/usr/bin/env python3
"""Validate the repo layout for the bilingual subtitle skill showcase."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the subtitle skill repo.")
    parser.add_argument(
        "--repo-root",
        default=str(Path(__file__).resolve().parents[1]),
        help="Repo root path",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    repo_root = Path(args.repo_root).resolve()

    errors: list[str] = []
    require_file(repo_root / "SKILL.md", repo_root, errors)
    require_file(repo_root / "AGENTS.md", repo_root, errors)
    require_file(repo_root / "agents" / "openai.yaml", repo_root, errors)
    require_file(repo_root / "scripts" / "subtitle_qc.py", repo_root, errors)
    require_file(repo_root / "references" / "workflow.md", repo_root, errors)
    require_file(repo_root / "references" / "review-checklist.md", repo_root, errors)
    require_file(repo_root / "references" / "ass-guidelines.md", repo_root, errors)
    require_file(repo_root / "README.md", repo_root, errors)
    require_file(repo_root / ".github" / "workflows" / "ci.yml", repo_root, errors)
    require_file(
        repo_root / ".agents" / "skills" / "subtitle-delivery-orchestrator" / "SKILL.md",
        repo_root,
        errors,
    )
    require_file(
        repo_root / ".agents" / "skills" / "subtitle-translation-producer" / "SKILL.md",
        repo_root,
        errors,
    )
    require_file(
        repo_root / ".agents" / "skills" / "subtitle-delivery-review" / "SKILL.md",
        repo_root,
        errors,
    )
    require_file(
        repo_root / "docs" / "harness" / "subtitle-delivery" / "team-spec.md",
        repo_root,
        errors,
    )
    require_file(repo_root / "examples" / "caa_zh.srt", repo_root, errors)
    require_file(repo_root / "examples" / "caa_en.srt", repo_root, errors)
    require_file(repo_root / "examples" / "caa_bilingual.srt", repo_root, errors)
    require_file(repo_root / "tests" / "test_subtitle_qc.py", repo_root, errors)

    if repo_root.joinpath("SKILL.md").is_file():
        validate_skill_md(repo_root / "SKILL.md", errors)
    for skill_path in repo_root.glob(".agents/skills/*/SKILL.md"):
        validate_skill_md(skill_path, errors)
    if repo_root.joinpath("agents", "openai.yaml").is_file():
        validate_openai_yaml(repo_root / "agents" / "openai.yaml", errors)

    try:
        subprocess.run(
            [sys.executable, "-m", "py_compile", str(repo_root / "scripts" / "subtitle_qc.py")],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        errors.append(f"subtitle_qc.py does not compile: {exc.stderr.strip()}")

    if errors:
        print("Repository validation failed:")
        for error in errors:
            print(f"- {error}")
        raise SystemExit(1)
    print(f"Repository validation passed: {repo_root}")


def require_file(path: Path, repo_root: Path, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"missing {path.relative_to(repo_root)}")


def validate_skill_md(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    if "[TODO:" in text:
        errors.append("SKILL.md still contains TODO placeholders")
    if not text.startswith("---"):
        errors.append("SKILL.md is missing frontmatter")
        return
    parts = text.split("---", 2)
    if len(parts) < 3:
        errors.append("SKILL.md frontmatter is not closed")
        return
    frontmatter = parts[1].strip().splitlines()
    values = {}
    for line in frontmatter:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip('"')
    if not values.get("name"):
        errors.append("SKILL.md frontmatter missing name")
    if not values.get("description"):
        errors.append("SKILL.md frontmatter missing description")


def validate_openai_yaml(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    required = [
        'display_name: "Bilingual Subtitle Workflow"',
        'short_description: "Polish and QA bilingual subtitles"',
        'default_prompt: "Use $bilingual-subtitle-workflow',
        "allow_implicit_invocation: true",
    ]
    for item in required:
        if item not in text:
            errors.append(f"agents/openai.yaml missing expected content: {item}")


if __name__ == "__main__":
    main()
