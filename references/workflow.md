# Workflow

## Intake

- If the user wants wording cleanup only, keep timestamps untouched.
- If the user provides two subtitle tracks, compare cue count and timestamps before rewriting text.
- If the user asks for ASS, assume `1920x1080` unless they give another frame size.
- If the source looks like rough ASR, inspect it first for filler, drift risk, repeated words, and music-only stretches.

## Polish

- Preserve names, dates, titles, and factual claims.
- Prefer short clauses and subtitle-friendly rhythm.
- Keep documentary and exhibition tone controlled.
- Avoid hype, slang, and overblown wording unless the source already uses it.
- Strip filler such as `uh`, `um`, `oh`, and repeated stumbles when they do not matter to final delivery.
- Break on thought units and phrase boundaries, not on raw character count alone.

## QA

- Check cue count, timestamp drift, line length, punctuation, and capitalization.
- Check bilingual order and whether the two languages remain aligned.
- Flag ambiguous lines instead of guessing.
- Verify that a requested correction was actually applied and did not leave a stale earlier error in place.
- Convert music-only stretches into explicit tags such as `[Music]` and `[音乐]` when the project uses text tags.

## Formatting

- Keep line breaks on phrase boundaries.
- Avoid three-line subtitles unless the user explicitly wants them.
- For bilingual layouts, keep the same order throughout the file.
- For split tracks, preserve cue-to-cue correspondence so timing changes remain easy in the editor.
