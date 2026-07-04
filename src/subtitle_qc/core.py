"""Core data structures and validation logic for subtitle QC."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

# Regular expressions
SRT_TIME_RE = re.compile(
    r"^(?P<start>\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(?P<end>\d{2}:\d{2}:\d{2}[,.]\d{3})$"
)
ASS_DIALOGUE_RE = re.compile(r"^Dialogue:\s*(.*)$", re.IGNORECASE)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
ASCII_LETTER_RE = re.compile(r"[A-Za-z]")
SENTENCE_END_RE = re.compile(r"[.!?]\s*$")
MID_BREAK_RE = re.compile(r"[,;:—-]\s*$")


@dataclass
class Cue:
    """Represents a single subtitle cue with timing and text content."""

    index: int
    start_ms: int
    end_ms: int
    lines: list[str]


def dominant_script(text: str) -> str:
    """
    Detect the dominant script in text.

    Returns 'zh' for Chinese, 'en' for English, 'mixed' for both, 'other' for neither.
    Uses 0.6 threshold: if CJK chars >= 60% of ASCII letters, text is Chinese-dominant.
    """
    zh = len(CJK_RE.findall(text))
    en = len(ASCII_LETTER_RE.findall(text))
    if zh == 0 and en == 0:
        return "other"
    if zh >= en * 0.6:
        return "zh"
    if en > zh * 0.6:
        return "en"
    return "mixed"


def visible_len(text: str) -> int:
    """Calculate visible character count excluding whitespace."""
    return len(re.sub(r"\s+", "", text))


def is_music_cue(lines: list[str]) -> bool:
    """Check if cue represents a music-only segment."""
    normalized = {line.strip().lower() for line in lines if line.strip()}
    return bool(normalized) and normalized.issubset({"[music]", "music", "[音乐]", "音乐"})


def infer_layout(lines: list[str]) -> str:
    """
    Infer subtitle layout from line content.

    Returns:
        - 'bilingual-zh-en': Chinese on top, English on bottom
        - 'bilingual-en-zh': English on top, Chinese on bottom
        - 'single': Single language or non-bilingual layout
    """
    if len(lines) != 2:
        return "single"
    top_script = dominant_script(lines[0])
    bottom_script = dominant_script(lines[1])
    if top_script == "zh" and bottom_script == "en":
        return "bilingual-zh-en"
    if top_script == "en" and bottom_script == "zh":
        return "bilingual-en-zh"
    return "single"


def inspect_cues(cues: Iterable[Cue]) -> dict[str, object]:
    """
    Analyze subtitle structure and content distribution.

    Returns statistical report including cue counts, line patterns,
    script distribution, and maximum character lengths.
    """
    cue_list = list(cues)
    line_scripts: Counter[str] = Counter()
    one_line = 0
    two_line = 0
    three_plus_line = 0
    music_cues = 0
    bilingual_zh_en = 0
    bilingual_en_zh = 0
    max_english = 0
    max_chinese = 0

    for cue in cue_list:
        lines = [line for line in cue.lines if line.strip()]
        if not lines:
            continue
        if is_music_cue(lines):
            music_cues += 1
        if len(lines) == 1:
            one_line += 1
        elif len(lines) == 2:
            two_line += 1
            layout = infer_layout(lines)
            if layout == "bilingual-zh-en":
                bilingual_zh_en += 1
            elif layout == "bilingual-en-zh":
                bilingual_en_zh += 1
        else:
            three_plus_line += 1

        for line in lines:
            script = dominant_script(line)
            line_scripts[script] += 1
            compact = visible_len(line)
            if script == "en":
                max_english = max(max_english, compact)
            if script == "zh":
                max_chinese = max(max_chinese, compact)

    duration_ms = 0
    if cue_list:
        duration_ms = max(cue_list[-1].end_ms - cue_list[0].start_ms, 0)

    return {
        "cue_count": len(cue_list),
        "duration_ms": duration_ms,
        "one_line_cues": one_line,
        "two_line_cues": two_line,
        "three_plus_line_cues": three_plus_line,
        "music_cues": music_cues,
        "bilingual_zh_en_cues": bilingual_zh_en,
        "bilingual_en_zh_cues": bilingual_en_zh,
        "max_english_chars": max_english,
        "max_chinese_chars": max_chinese,
        "line_script_counts": dict(line_scripts),
    }


def qc_cues(
    cues: Iterable[Cue],
    *,
    layout: str,
    max_english_chars: int,
    max_chinese_chars: int,
    tolerance_ms: int,
) -> list[str]:
    """
    Perform quality control validation on subtitle cues.

    Checks for:
    - Timing overlaps
    - Character limit violations
    - Bilingual layout consistency
    - Capitalization after punctuation
    - Empty cues

    Returns list of human-readable issue descriptions.
    """
    issues: list[str] = []
    previous_end: int | None = None
    previous_english_tail: str | None = None

    for cue in cues:
        lines = [line for line in cue.lines if line.strip()]
        if not lines:
            issues.append(f"Cue {cue.index}: empty text block")
            continue

        # Check timing overlap
        if previous_end is not None and cue.start_ms < previous_end - tolerance_ms:
            issues.append(
                f"Cue {cue.index}: overlaps previous cue by {previous_end - cue.start_ms} ms"
            )
        previous_end = cue.end_ms

        # Check line count
        if len(lines) > 2:
            issues.append(f"Cue {cue.index}: more than two visible lines")

        # Determine expected layout
        expected_layout = infer_layout(lines) if layout == "auto" else layout

        # Validate bilingual layout
        if expected_layout != "single":
            if len(lines) < 2:
                issues.append(f"Cue {cue.index}: expected two lines for bilingual layout")
            elif len(lines) > 2:
                issues.append(f"Cue {cue.index}: more than two lines in bilingual layout")
            else:
                top, bottom = lines[0], lines[1]
                if expected_layout == "bilingual-zh-en":
                    if dominant_script(top) != "zh":
                        issues.append(f"Cue {cue.index}: top line does not read like Chinese")
                    if dominant_script(bottom) != "en":
                        issues.append(f"Cue {cue.index}: bottom line does not read like English")
                else:
                    if dominant_script(top) != "en":
                        issues.append(f"Cue {cue.index}: top line does not read like English")
                    if dominant_script(bottom) != "zh":
                        issues.append(f"Cue {cue.index}: bottom line does not read like Chinese")

        # Check character limits
        for line_no, line in enumerate(lines, start=1):
            script = dominant_script(line)
            compact = visible_len(line)
            if script == "en" and compact > max_english_chars:
                issues.append(
                    f"Cue {cue.index} line {line_no}: English line is long ({compact} chars)"
                )
            if script == "zh" and compact > max_chinese_chars:
                issues.append(
                    f"Cue {cue.index} line {line_no}: Chinese line is long ({compact} chars)"
                )

        # Check capitalization within cue (line breaks)
        for left, right in zip(lines, lines[1:]):
            if dominant_script(left) != "en" or dominant_script(right) != "en":
                continue
            if SENTENCE_END_RE.search(left) and re.match(r"^[a-z]", right.strip()):
                issues.append(
                    f"Cue {cue.index}: sentence break keeps lowercase start after punctuation"
                )
            if MID_BREAK_RE.search(left) and re.match(r"^[A-Z]", right.strip()):
                issues.append(
                    f"Cue {cue.index}: consider lowercase after a mid-sentence break"
                )

        # Check capitalization between cues
        english_lines = [line for line in lines if dominant_script(line) == "en"]
        if previous_english_tail and english_lines:
            first_english = english_lines[0].strip()
            if SENTENCE_END_RE.search(previous_english_tail) and re.match(
                r"^[a-z]", first_english
            ):
                issues.append(
                    f"Cue {cue.index}: English cue starts lowercase after sentence-ending punctuation"
                )
            if MID_BREAK_RE.search(previous_english_tail) and re.match(
                r"^[A-Z]", first_english
            ):
                issues.append(
                    f"Cue {cue.index}: English cue starts uppercase after a mid-sentence break"
                )
        if english_lines:
            previous_english_tail = english_lines[-1]

    return issues


def compare_tracks(
    zh_cues: list[Cue], en_cues: list[Cue], *, tolerance_ms: int
) -> list[str]:
    """
    Compare timing between separate Chinese and English subtitle tracks.

    Validates:
    - Cue count parity
    - Start/end time alignment within tolerance
    - Non-empty content on both sides
    """
    issues: list[str] = []
    if len(zh_cues) != len(en_cues):
        issues.append(f"cue count mismatch: zh={len(zh_cues)} en={len(en_cues)}")

    for idx, (zh, en) in enumerate(zip(zh_cues, en_cues), start=1):
        start_gap = abs(zh.start_ms - en.start_ms)
        end_gap = abs(zh.end_ms - en.end_ms)
        if start_gap > tolerance_ms:
            issues.append(f"Cue {idx}: start time drift is {start_gap} ms")
        if end_gap > tolerance_ms:
            issues.append(f"Cue {idx}: end time drift is {end_gap} ms")
        if not zh.lines or not en.lines:
            issues.append(f"Cue {idx}: one side is empty")
    return issues
