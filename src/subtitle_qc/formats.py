"""Subtitle format parsers for SRT, ASS, and base abstractions."""

from __future__ import annotations

import re
from pathlib import Path

from .core import ASS_DIALOGUE_RE, SRT_TIME_RE, Cue


def load_cues(path: Path) -> list[Cue]:
    """
    Load subtitle cues from file, auto-detecting format by extension.

    Supports:
    - .srt (SubRip)
    - .ass (Advanced SubStation Alpha)

    Handles UTF-8 with BOM.
    """
    text = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.lower()
    if suffix == ".ass":
        return parse_ass(text)
    return parse_srt(text)


def parse_srt(text: str) -> list[Cue]:
    """
    Parse SRT (SubRip) format subtitle file.

    Format:
        1
        00:00:01,000 --> 00:00:03,000
        First subtitle line
        Second subtitle line

        2
        00:00:04,000 --> 00:00:06,000
        Next subtitle
    """
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.strip())
    for raw_block in blocks:
        block = raw_block.strip()
        if not block:
            continue
        lines = [line.rstrip("\r") for line in block.splitlines()]
        if len(lines) < 2:
            continue
        idx = parse_int(lines[0], default=len(cues) + 1)
        match = SRT_TIME_RE.match(lines[1].strip())
        if not match:
            continue
        cues.append(
            Cue(
                index=idx,
                start_ms=timecode_to_ms(match.group("start")),
                end_ms=timecode_to_ms(match.group("end")),
                lines=lines[2:],
            )
        )
    return cues


def parse_ass(text: str) -> list[Cue]:
    """
    Parse ASS (Advanced SubStation Alpha) format subtitle file.

    Extracts Dialogue lines from [Events] section.
    Converts ASS line breaks (\\N) to newlines.
    """
    cues: list[Cue] = []
    in_events = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower() == "[events]":
            in_events = True
            continue
        if stripped.startswith("[") and stripped.lower() != "[events]":
            in_events = False
        if not in_events:
            continue
        match = ASS_DIALOGUE_RE.match(stripped)
        if not match:
            continue
        fields = match.group(1).split(",", 9)
        if len(fields) < 10:
            continue
        cues.append(
            Cue(
                index=len(cues) + 1,
                start_ms=ass_timecode_to_ms(fields[1].strip()),
                end_ms=ass_timecode_to_ms(fields[2].strip()),
                lines=fields[9].replace(r"\N", "\n").splitlines(),
            )
        )
    return cues


def timecode_to_ms(value: str) -> int:
    """
    Convert SRT timecode to milliseconds.

    Format: HH:MM:SS,mmm or HH:MM:SS.mmm
    Example: "00:01:23,456" -> 83456
    """
    hours, minutes, seconds, millis = re.split(r"[:,.]", value)
    return (
        int(hours) * 3_600_000 + int(minutes) * 60_000 + int(seconds) * 1_000 + int(millis)
    )


def ass_timecode_to_ms(value: str) -> int:
    """
    Convert ASS timecode to milliseconds.

    Format: H:MM:SS.cc (centiseconds)
    Example: "0:01:23.45" -> 83450
    """
    hours, minutes, seconds = value.split(":")
    sec, hundredths = seconds.split(".")
    return (
        int(hours) * 3_600_000
        + int(minutes) * 60_000
        + int(sec) * 1_000
        + int(hundredths) * 10
    )


def parse_int(value: str, default: int) -> int:
    """Parse integer with fallback to default if parsing fails."""
    try:
        return int(value.strip())
    except ValueError:
        return default
