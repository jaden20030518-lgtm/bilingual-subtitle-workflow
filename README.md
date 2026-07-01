# Bilingual Subtitle Workflow

[![CI](https://github.com/jaden20030518-lgtm/bilingual-subtitle-workflow/actions/workflows/ci.yml/badge.svg)](https://github.com/jaden20030518-lgtm/bilingual-subtitle-workflow/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](scripts/subtitle_qc.py)

This repo packages a real bilingual subtitle delivery process into a small, testable workflow system.

It is built from an actual production-style subtitle loop: rough transcript or ASR in, delivery-ready subtitle output out, with explicit intake, polish, review, and validation in between.

Subtitle delivery workflow for:
- bilingual `SRT` / `ASS`
- producer-reviewer subtitle QA
- deterministic `inspect / qc / compare / style` checks

What this project demonstrates:
- turning a messy human workflow into a reusable engineering workflow
- separating generation from acceptance review
- combining lightweight agent contracts with deterministic CLI checks
- validating subtitle quality with runnable examples, tests, and CI

This is not a prompt collection. It is a compact workflow repo.

## Why This Exists

Subtitle work often looks simple from the outside, but production-ready bilingual subtitles fail in repeatable ways:
- English reads like literal translation notes instead of subtitle English
- Chinese and English drift apart by cue
- line breaks happen at bad phrase boundaries
- filler words and ASR debris survive into the final file
- music-only sections are inconsistently handled
- a “looks fine” draft gets shipped without a real review gate

This repo makes those failure modes explicit and gives them a workflow shape.

## What It Solves

- rough ASR or raw subtitle drafts that need cleanup
- separate Chinese and English tracks that must stay aligned
- delivery review for documentary, exhibition, interview, and vlog subtitles
- restrained ASS styling instead of flashy template-heavy subtitle looks

## Workflow

Architecture:
- `Pipeline`
- `Producer-Reviewer`

Operationally, the workflow is:
1. `input`: take rough ASR, raw SRT, or split Chinese/English tracks.
2. `intake`: inspect structure, cue count, line makeup, and obvious risk points.
3. `polish`: revise wording, remove filler, and normalize music cues without changing meaning.
4. `review`: check alignment, drift, line breaks, punctuation, and delivery readiness.
5. `delivery`: finalize the requested SRT or ASS-facing output.

Core quality risks covered by the workflow:
- phrase-level line breaking
- bilingual cue alignment
- filler cleanup
- music cue normalization
- delivery review before approval

## Design Choices

- No heavy framework: the workflow is expressed through markdown contracts plus a small Python CLI.
- Producer and reviewer are split on purpose: subtitle generation and delivery approval are different jobs.
- Examples are synthetic but runnable: the repo favors reproducible demos over private client files.
- Validation is part of the product: repo checks, unit tests, and CLI smoke runs are first-class, not afterthoughts.

## What Is In The Repo

- a root skill for subtitle-oriented Codex behavior
- repo-local specialist roles: orchestrator, producer, reviewer
- a deterministic CLI for `inspect`, `qc`, `compare`, and `style`
- example SRT files for demo and regression use
- CI and repo validation for structural and behavioral checks

## Repository Layout

- `SKILL.md` - root skill entry point
- `AGENTS.md` - repo-wide operating rules
- `agents/openai.yaml` - UI metadata
- `.agents/skills/` - repo-local orchestrator and specialist roles
- `docs/harness/subtitle-delivery/team-spec.md` - durable workflow contract
- `scripts/subtitle_qc.py` - deterministic intake, QC, compare, and style helper
- `scripts/validate_repo.py` - structure validator used by CI
- `references/` - compact workflow, review, and ASS rules
- `examples/` - small synthetic SRT samples for demos
- `tests/` - unit tests for the QC helper

## Quick Demo

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests
python3 scripts/subtitle_qc.py inspect examples/caa_bilingual.srt
python3 scripts/subtitle_qc.py inspect examples/caa_en.srt
python3 scripts/subtitle_qc.py qc examples/caa_bilingual.srt
python3 scripts/subtitle_qc.py compare examples/caa_zh.srt examples/caa_en.srt
python3 scripts/subtitle_qc.py style
```

What the demo shows:
- `inspect`: what kind of subtitle file you are dealing with
- `qc`: whether a bilingual subtitle file passes basic delivery checks
- `compare`: whether split Chinese and English tracks still align
- `style`: practical ASS defaults for restrained documentary delivery

## Why This Is More Than One Skill

A single skill is useful for selection and operating rules, but the actual work is broader:
- the producer step needs polish and translation judgment
- the reviewer step needs a separate acceptance gate
- the final output needs deterministic checks, not just prose guidance

That is why this repo includes both:
- skill artifacts for agent behavior
- scripts and tests for repeatable engineering validation

## Quality Bar

- English should read like subtitle English, not literal translation notes.
- Chinese and English should stay aligned by cue, not just by general meaning.
- Filler words and ASR debris should be removed if they do not survive in the final cut.
- Music-only sections should be tagged consistently, not left as broken text.
- ASS styling should stay restrained and documentary-friendly.

## Good GitHub About Text

Short description:
- `A small workflow system for delivery-ready bilingual subtitles, with agent roles, QC CLI, tests, and CI.`

Repository website/about tagline:
- `Turns real subtitle translation and review work into a testable producer-reviewer workflow.`
