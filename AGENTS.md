# Repository Guidance

## Purpose

This repo showcases a real bilingual subtitle delivery workflow as a small engineering system.

## Keep It Tight

- Prefer deterministic scripts and short markdown contracts over large frameworks.
- Keep subtitle rules aligned with real delivery needs: meaning, line breaks, alignment, and review.
- Treat `scripts/validate_repo.py` and `python3 -m unittest discover -s tests` as the baseline checks.

## Canonical Entry Points

- `SKILL.md` for Codex behavior
- `docs/harness/subtitle-delivery/team-spec.md` for workflow shape
- `scripts/subtitle_qc.py` for inspection, QC, compare, and style defaults
- `examples/` for runnable demo files
