---
name: subtitle-delivery-review
description: Review bilingual subtitle work against a delivery gate covering meaning, naturalness, line breaking, bilingual alignment, punctuation, and ASS-ready readability.
---

# Subtitle Delivery Review

## When to Use

- Use this skill after translation or polish is complete.
- Use it when the question is whether a subtitle file is ready to deliver.
- Do not use it as the primary generator.

## Required Inputs

- source or reference subtitle material
- revised subtitle output
- any layout requirement such as separate tracks, bilingual cues, or ASS delivery

## Workflow

1. Check meaning preservation and missing information.
2. Check whether English reads naturally for subtitles.
3. Check whether Chinese and English stay aligned by cue.
4. Check line breaks, punctuation, capitalization, and stale ASR fragments.
5. Use `python3 scripts/subtitle_qc.py qc ...` and `compare ...` as deterministic support, not as a substitute for judgment.
6. Return one of:
   - `pass`
   - `fix`
   - `redo`

## Outputs

- `_workspace/02_review_delivery-gate.md` with:
  - status
  - blocking issues
  - exact fix targets
  - residual risks, if any

## Validation

- cite concrete cue-level issues
- prefer minimal necessary fixes when the file is already close
- if the file is structurally wrong, request `redo` instead of a vague polish loop
