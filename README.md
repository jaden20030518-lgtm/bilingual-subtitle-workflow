# Bilingual Subtitle Workflow

[![CI](https://github.com/jaden20030518-lgtm/bilingual-subtitle-workflow/actions/workflows/ci.yml/badge.svg)](https://github.com/jaden20030518-lgtm/bilingual-subtitle-workflow/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB.svg)](https://www.python.org/)

**Professional bilingual subtitle quality assurance tool with production-ready workflow automation.**

This repo packages a real bilingual subtitle delivery process into a small, testable workflow system with a modern Python CLI tool.

## Features

- ✅ **Reading Speed Analysis**: Industry-standard CPS (characters per second) calculation with language-aware thresholds
- ✅ **Rich Terminal Output**: Colorized validation reports with beautiful tables
- ✅ **Configurable Quality Checks**: Customize character limits, timing tolerance, and layout preferences
- ✅ **Multi-Format Support**: SRT and ASS subtitle formats
- ✅ **Producer-Reviewer Workflow**: Separate generation from acceptance review
- ✅ **Deterministic Validation**: Character limits, timing overlap, bilingual alignment, capitalization
- ✅ **Language-Aware Analysis**: Chinese/English script detection with configurable thresholds
- ✅ **Modern Python Package**: Clean architecture with type hints, modular design
- ✅ **Comprehensive Testing**: 29 unit tests covering all core functionality
- ✅ **CI/CD Ready**: GitHub Actions integration with multi-version Python testing (3.9-3.12)

> 📸 **[See CLI Output Examples](docs/cli-output-examples.md)** - View colorized terminal output screenshots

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

## Installation

### Via pip (recommended)

```bash
pip install -e .
```

After installation, use the `subtitle-qc` command directly:

```bash
subtitle-qc --help
```

### Development mode

For development without installation:

```bash
python3 subtitle-qc.py --help
```

## Repository Layout

```
bilingual-subtitle-workflow/
├── src/subtitle_qc/          # Main Python package
│   ├── cli.py                # Command-line interface
│   ├── core.py               # Validation logic
│   ├── formats.py            # SRT/ASS parsers
│   ├── config.py             # Configuration management
│   └── output.py             # Rich terminal output
├── .agents/skills/           # Agent workflow orchestration
├── scripts/                  # Legacy scripts and validators
├── tests/                    # Unit tests
├── examples/                 # Sample subtitle files
├── references/               # Workflow documentation
├── pyproject.toml           # Modern Python packaging
└── CONTRIBUTING.md          # Development guide
```

## Quick Demo

```bash
# Validate repository structure
python3 scripts/validate_repo.py

# Run tests
pytest tests/

# Inspect subtitle file structure
subtitle-qc inspect examples/caa_bilingual.srt

# Check quality of bilingual subtitles
subtitle-qc qc examples/caa_bilingual.srt

# Compare Chinese and English tracks for timing alignment
subtitle-qc compare examples/caa_zh.srt examples/caa_en.srt

# Get recommended ASS styling defaults
subtitle-qc style --width 1920 --height 1080
```

## Configuration

Create a `.subtitle_qc.yml` file in your project root or `~/.subtitle_qc.yml` in your home directory:

```yaml
# Character limits per line
max_english_chars: 42
max_chinese_chars: 18

# Timing tolerance in milliseconds
tolerance_ms: 120

# Expected subtitle layout
# Options: auto, single, bilingual-zh-en, bilingual-en-zh
layout: auto

# Output preferences
verbose: false
color: true
```

Configuration precedence (highest to lowest):
1. Command-line arguments (e.g., `--max-english-chars 50`)
2. Project config (`.subtitle_qc.yml` in current directory)
3. User config (`~/.subtitle_qc.yml` in home directory)
4. Built-in defaults

See `.subtitle_qc.example.yml` for a complete example.

## CLI Usage

### Inspect Command

Analyze subtitle file structure and content distribution:

```bash
subtitle-qc inspect examples/caa_bilingual.srt
subtitle-qc inspect examples/caa_bilingual.srt --json  # JSON output
```

Output includes:
- Cue count and duration
- Line pattern distribution (1-line, 2-line, 3+ lines)
- Music cue count
- Bilingual layout detection
- Maximum character lengths by language
- Script distribution statistics

### QC Command

Validate subtitle quality with configurable checks:

```bash
subtitle-qc qc examples/caa_bilingual.srt
subtitle-qc qc file.srt --max-english-chars 50 --layout bilingual-zh-en
subtitle-qc qc file.srt --tolerance-ms 200
```

Validates:
- Character limits per line (language-aware)
- Timing overlaps between cues
- Bilingual layout consistency
- Capitalization after punctuation
- Empty cues

### Compare Command

Verify timing alignment between separate language tracks:

```bash
subtitle-qc compare chinese.srt english.srt
subtitle-qc compare chinese.srt english.srt --tolerance-ms 150
```

Checks:
- Cue count parity
- Start/end time drift
- Empty content on either side

### Style Command

Get recommended ASS styling parameters:

```bash
subtitle-qc style
subtitle-qc style --width 1920 --height 1080 --layout bilingual-zh-en
subtitle-qc style --width 1080 --height 1920  # Vertical video
```

Outputs frame-size-aware recommendations for fonts, sizes, colors, and margins.

### Speed Command

Analyze reading speed (characters per second) for subtitle readability:

```bash
subtitle-qc speed examples/caa_bilingual.srt
subtitle-qc speed file.srt --json  # JSON output for integration
```

**What it analyzes:**
- **CPS (Characters Per Second)**: Industry-standard metric for subtitle readability
- **Language-aware thresholds**: Different comfortable reading speeds for English vs Chinese
  - English: 15-20 CPS comfortable, 21-25 CPS fast, >25 CPS too fast
  - Chinese: 8-12 CPS comfortable, 13-15 CPS fast, >15 CPS too fast
- **Issue detection**: Flags subtitles that are too fast, too slow, or borderline
- **Actionable recommendations**: Specific timing adjustments or text reduction suggestions

**Why this matters:**
Reading speed analysis is critical for professional subtitle delivery. Subtitles that flash too quickly frustrate viewers, while subtitles that linger too long disrupt pacing. This feature demonstrates domain expertise in the subtitle industry and shows understanding of cognitive load in reading comprehension.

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
