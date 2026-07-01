# Subtitle Delivery Team Spec

## Goal

Turn rough transcript or subtitle material into delivery-ready bilingual subtitles with a clear producer-reviewer loop, deterministic QC support, and restrained ASS styling guidance.

## Inputs

- transcript, rough ASR, or source subtitle files
- target output format
- fixed naming, terminology, or title requirements
- constraints on whether timestamps may change

## Outputs

- delivery-ready subtitle file or paired subtitle tracks
- review artifact explaining pass, fix, or redo
- optional ASS style defaults

## Roles

| Role | Responsibility | Reusable skill | Writes |
| --- | --- | --- | --- |
| orchestrator | own phase order, routing, and validation | `.agents/skills/subtitle-delivery-orchestrator/SKILL.md` | `_workspace/00_input/request-summary.md` |
| producer | translate, polish, align, and prepare subtitle text | `.agents/skills/subtitle-translation-producer/SKILL.md` | `_workspace/01_producer_revised-subtitles.md` |
| reviewer | accept, reject, or request fixes against the delivery gate | `.agents/skills/subtitle-delivery-review/SKILL.md` | `_workspace/02_review_delivery-gate.md` |

## Phase Order

### Phase 1: Intake

- input sources:
  - user request
  - subtitle files or transcript
- actions:
  - identify whether the job is polish, translation, audit, or delivery formatting
  - inspect the subtitle structure with `scripts/subtitle_qc.py inspect`
- output files:
  - `_workspace/00_input/request-summary.md`
- completion criteria:
  - output format and timing constraints are explicit

### Phase 2: Producer Pass

- input sources:
  - `_workspace/00_input/request-summary.md`
  - source subtitle material
- actions:
  - revise wording
  - remove filler
  - preserve cue alignment
  - normalize music-only cues
- output files:
  - `_workspace/01_producer_revised-subtitles.md`
- completion criteria:
  - revised subtitle text exists in the requested structure

### Phase 3: Review Gate

- input sources:
  - original material
  - `_workspace/01_producer_revised-subtitles.md`
- actions:
  - run deterministic QC support
  - check meaning, naturalness, line breaking, and alignment
- output files:
  - `_workspace/02_review_delivery-gate.md`
- completion criteria:
  - review returns `pass`, `fix`, or `redo`

### Phase 4: Delivery

- input sources:
  - producer output
  - review output
- actions:
  - apply bounded fixes if needed
  - generate ASS style defaults if requested
- output files:
  - `_workspace/final/delivery-summary.md`
- completion criteria:
  - final output matches the requested format and review state

## Handoff Files

| From | To | File | Purpose |
| --- | --- | --- | --- |
| orchestrator | producer | `_workspace/00_input/request-summary.md` | freeze scope, format, and constraints |
| producer | reviewer | `_workspace/01_producer_revised-subtitles.md` | review a stable candidate instead of a moving draft |
| reviewer | orchestrator | `_workspace/02_review_delivery-gate.md` | determine pass, fix, or redo |

## Failure Policy

- retry policy:
  - one bounded producer revision after a `fix` review
- partial completion policy:
  - if translation is usable but proper nouns remain uncertain, deliver with explicit flags
- conflict resolution policy:
  - reviewer judgment wins on delivery readiness
- escalation trigger:
  - cue-count drift, systemic mistranslation, or unresolved ambiguity after one revision

## Removable Model-Specific Logic

- temporary prompt tweaks for one ASR model should stay outside the core role contracts
- style heuristics tied to one editor can be removed without changing the workflow phases

## Validation Checks

- structural checks:
  - repo validation
  - subtitle QC
- content checks:
  - meaning preservation
  - bilingual alignment
  - punctuation and casing continuity
- scenario tests:
  - single-track QC
  - split-track drift detection

## Test Scenarios

### Normal flow

- request:
  - polish a Chinese/English exhibition subtitle pair and keep timing fixed
- expected phase outputs:
  - request summary
  - producer revision
  - review gate
  - delivery summary
- expected final output:
  - aligned delivery-ready subtitles

### Failure flow

- failure point:
  - Chinese and English tracks no longer match by cue count
- expected fallback behavior:
  - stop further polish and run compare first
- expected reporting:
  - explicit mismatch note in the review gate artifact
