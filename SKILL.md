---
name: bilingual-subtitle-workflow
description: Polish, audit, merge, and format bilingual subtitles for documentary, exhibition, vlog, interview, and educational videos. Use when Codex needs to revise Chinese/English subtitles, align two subtitle tracks, fix line breaks, review SRT/ASS delivery quality, or produce restrained ASS styling.
---

# Bilingual Subtitle Workflow

Use this skill for subtitle jobs that need both language cleanup and delivery formatting.

## Workflow

1. Identify the job type first.
   - `polish`: improve wording while preserving meaning.
   - `audit`: check translation quality, timing, line breaks, and bilingual consistency.
   - `format`: prepare SRT or ASS for delivery.

2. Preserve facts and intent.
   - Keep names, dates, titles, timecodes, and speaker meaning unchanged unless the source is wrong.
   - Do not add interpretation, hype, or extra explanation.

3. Polish for subtitle reading.
   - Prefer short clauses over long formal sentences.
   - Keep English natural, concise, and grammatically clean.
   - Keep Chinese readable and compact.

4. Apply bilingual layout rules.
   - Keep the two languages semantically aligned.
   - Use a consistent order unless the user asks otherwise.
   - Break lines on phrase boundaries, not arbitrary width alone.

5. Default ASS styling to documentary restraint.
   - Use `1920x1080` unless the user says otherwise.
   - Prefer visible outline, modest shadow, and balanced margins.
   - Keep bilingual captions clean rather than flashy.

## Use the Script

Use [`scripts/subtitle_qc.py`](scripts/subtitle_qc.py) when you need deterministic checks for:
- intake inspection
- line length
- bilingual order
- timestamp drift between Chinese and English tracks
- obvious casing and punctuation issues
- practical ASS style defaults

For repo-local end-to-end orchestration, use:
- [`.agents/skills/subtitle-delivery-orchestrator/SKILL.md`](/Users/xuyiwei/bilingual-subtitle-workflow/.agents/skills/subtitle-delivery-orchestrator/SKILL.md)
- [`docs/harness/subtitle-delivery/team-spec.md`](/Users/xuyiwei/bilingual-subtitle-workflow/docs/harness/subtitle-delivery/team-spec.md)

## Output Rules

- Return the requested artifact directly: polished subtitles, revised SRT, audit notes, or ASS style guidance.
- If the user gives ambiguous source text, flag the line instead of guessing.
- If several valid stylistic choices exist, prefer the least flashy option that still reads cleanly.
- For pair-based subtitle work, check alignment before rewriting wording.

## References

- Read [`references/workflow.md`](references/workflow.md) for the compact operating rules.
- Read [`references/review-checklist.md`](references/review-checklist.md) for the delivery gate used in real subtitle polish loops.
- Read [`references/ass-guidelines.md`](references/ass-guidelines.md) when the user asks for ASS style or subtitle presentation guidance.
