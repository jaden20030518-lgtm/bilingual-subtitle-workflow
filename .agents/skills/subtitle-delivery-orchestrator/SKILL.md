---
name: subtitle-delivery-orchestrator
description: Coordinate end-to-end bilingual subtitle delivery from rough transcript or separate subtitle tracks through intake, polish, review, and restrained ASS-ready formatting.
---

# Subtitle Delivery Orchestrator

## When to Use

- Use this skill when the request is a full subtitle delivery workflow, not a one-line fix.
- Use it when rough ASR, source SRT, bilingual alignment, and final review all matter.
- Do not use it for isolated wording polish that the root skill can handle directly.

## Required Inputs

- source subtitle file, transcript, or separate Chinese and English tracks
- target output format: `SRT`, `ASS`, separate tracks, or bilingual delivery
- any fixed terminology, title casing, or style requirements
- whether timestamps must remain unchanged

## Workflow

1. Snapshot the request in `_workspace/00_input/request-summary.md`.
2. Run intake checks with `python3 scripts/subtitle_qc.py inspect ...`.
3. Route wording, translation, and alignment work to `subtitle-translation-producer`.
4. Route acceptance review to `subtitle-delivery-review`.
5. If separate tracks exist, run `python3 scripts/subtitle_qc.py compare zh.srt en.srt`.
6. If delivery styling is needed, run `python3 scripts/subtitle_qc.py style`.
7. Preserve the review result and final decision in `_workspace/final/`.

## Outputs

- `_workspace/00_input/request-summary.md`
- `_workspace/01_producer_revised-subtitles.md`
- `_workspace/02_review_delivery-gate.md`
- `_workspace/final/delivery-summary.md`

## Failure Policy

- If cue counts drift unexpectedly, stop and compare tracks before further polish.
- If proper nouns or exhibition titles are uncertain, flag them instead of guessing.
- If review finds systemic mistranslation or broken alignment, redo the producer pass once with the review notes applied.

## Validation

- Intake inspection runs before rewriting.
- QC runs before delivery.
- Separate-track comparison runs whenever Chinese and English are split.
- Final output is not accepted until the review step returns `pass` or a bounded `fix` result.
