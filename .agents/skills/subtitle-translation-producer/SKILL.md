---
name: subtitle-translation-producer
description: Produce polished Chinese, English, or bilingual subtitle text that preserves meaning, reads naturally, and stays aligned for delivery editing.
---

# Subtitle Translation Producer

## When to Use

- Use this skill to translate, polish, or lightly rewrite subtitle text for delivery.
- Use it when separate language tracks must stay semantically aligned by cue.
- Do not use it for final acceptance review; hand that off to `subtitle-delivery-review`.

## Required Inputs

- source subtitle text or transcript
- cue structure and timecode constraints
- target language direction
- any fixed names, titles, or style notes

## Workflow

1. Preserve the source meaning first.
2. Strip filler and obvious ASR noise that should not survive in the final cut.
3. Make English read like subtitle English, not phrase-by-phrase translation notes.
4. Keep Chinese compact and readable.
5. Break lines by thought unit and phrase boundary.
6. Mark music-only sections consistently when the project uses explicit tags.
7. If there are two tracks, keep cue counts and semantic units aligned.

## Outputs

- revised subtitle text that keeps numbering and timing stable unless the request allows timing edits
- concise note for any ambiguous line that cannot be safely guessed

## Validation

- run `python3 scripts/subtitle_qc.py qc ...` after revision
- run `python3 scripts/subtitle_qc.py compare ...` when separate tracks are used
- re-check lines that were explicitly corrected by the reviewer or user
