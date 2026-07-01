#!/usr/bin/env python3
"""Deterministic QC helpers for bilingual subtitles."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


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
    index: int
    start_ms: int
    end_ms: int
    lines: list[str]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="QC bilingual subtitle files.")
    sub = parser.add_subparsers(dest="command", required=True)

    qc = sub.add_parser("qc", help="Check a single subtitle file.")
    qc.add_argument("file", help="Path to .srt or .ass")
    qc.add_argument(
        "--layout",
        choices=("auto", "single", "bilingual-zh-en", "bilingual-en-zh"),
        default="auto",
    )
    qc.add_argument("--max-english-chars", type=int, default=42)
    qc.add_argument("--max-chinese-chars", type=int, default=18)
    qc.add_argument("--tolerance-ms", type=int, default=120)

    inspect = sub.add_parser("inspect", help="Inspect subtitle structure and line makeup.")
    inspect.add_argument("file", help="Path to .srt or .ass")
    inspect.add_argument("--json", action="store_true", dest="json_output")

    compare = sub.add_parser("compare", help="Compare Chinese and English subtitle tracks.")
    compare.add_argument("zh_file", help="Path to the Chinese track")
    compare.add_argument("en_file", help="Path to the English track")
    compare.add_argument("--tolerance-ms", type=int, default=120)

    style = sub.add_parser("style", help="Print practical ASS style defaults.")
    style.add_argument("--width", type=int, default=1920)
    style.add_argument("--height", type=int, default=1080)
    style.add_argument(
        "--layout",
        choices=("bilingual-zh-en", "bilingual-en-zh"),
        default="bilingual-zh-en",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.command == "qc":
        cues = load_cues(Path(args.file))
        issues = qc_cues(
            cues,
            layout=args.layout,
            max_english_chars=args.max_english_chars,
            max_chinese_chars=args.max_chinese_chars,
            tolerance_ms=args.tolerance_ms,
        )
        print_report(Path(args.file), issues, len(cues))
        raise SystemExit(1 if issues else 0)
    if args.command == "inspect":
        cues = load_cues(Path(args.file))
        report = inspect_cues(cues)
        print_inspection_report(Path(args.file), report, json_output=args.json_output)
        return
    if args.command == "compare":
        zh_cues = load_cues(Path(args.zh_file))
        en_cues = load_cues(Path(args.en_file))
        issues = compare_tracks(zh_cues, en_cues, tolerance_ms=args.tolerance_ms)
        print_report(
            Path(args.zh_file),
            issues,
            min(len(zh_cues), len(en_cues)),
            prefix=f"{Path(args.zh_file).name} vs {Path(args.en_file).name}",
        )
        raise SystemExit(1 if issues else 0)
    if args.command == "style":
        print_style_defaults(args.width, args.height, args.layout)
        return


def load_cues(path: Path) -> list[Cue]:
    text = path.read_text(encoding="utf-8-sig")
    suffix = path.suffix.lower()
    if suffix == ".ass":
        return parse_ass(text)
    return parse_srt(text)


def parse_srt(text: str) -> list[Cue]:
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
    hours, minutes, seconds, millis = re.split(r"[:,.]", value)
    return (
        int(hours) * 3_600_000
        + int(minutes) * 60_000
        + int(seconds) * 1_000
        + int(millis)
    )


def ass_timecode_to_ms(value: str) -> int:
    hours, minutes, seconds, centis = value.split(":")
    sec, hundredths = seconds.split(".")
    return (
        int(hours) * 3_600_000
        + int(minutes) * 60_000
        + int(sec) * 1_000
        + int(hundredths) * 10
    )


def parse_int(value: str, default: int) -> int:
    try:
        return int(value.strip())
    except ValueError:
        return default


def dominant_script(text: str) -> str:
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
    return len(re.sub(r"\s+", "", text))


def is_music_cue(lines: list[str]) -> bool:
    normalized = {line.strip().lower() for line in lines if line.strip()}
    return bool(normalized) and normalized.issubset({"[music]", "music", "[音乐]", "音乐"})


def infer_layout(lines: list[str]) -> str:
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
    issues: list[str] = []
    previous_end: int | None = None
    previous_english_tail: str | None = None
    for cue in cues:
        lines = [line for line in cue.lines if line.strip()]
        if not lines:
            issues.append(f"Cue {cue.index}: empty text block")
            continue

        if previous_end is not None and cue.start_ms < previous_end - tolerance_ms:
            issues.append(
                f"Cue {cue.index}: overlaps previous cue by {previous_end - cue.start_ms} ms"
            )
        previous_end = cue.end_ms

        if len(lines) > 2:
            issues.append(f"Cue {cue.index}: more than two visible lines")

        expected_layout = infer_layout(lines) if layout == "auto" else layout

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

        english_lines = [line for line in lines if dominant_script(line) == "en"]
        if previous_english_tail and english_lines:
            first_english = english_lines[0].strip()
            if SENTENCE_END_RE.search(previous_english_tail) and re.match(r"^[a-z]", first_english):
                issues.append(
                    f"Cue {cue.index}: English cue starts lowercase after sentence-ending punctuation"
                )
            if MID_BREAK_RE.search(previous_english_tail) and re.match(r"^[A-Z]", first_english):
                issues.append(
                    f"Cue {cue.index}: English cue starts uppercase after a mid-sentence break"
                )
        if english_lines:
            previous_english_tail = english_lines[-1]

    return issues


def compare_tracks(zh_cues: list[Cue], en_cues: list[Cue], *, tolerance_ms: int) -> list[str]:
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


def print_report(path: Path, issues: list[str], cue_count: int, *, prefix: str | None = None) -> None:
    label = prefix or path.name
    if not issues:
        print(f"{label}: OK ({cue_count} cues)")
        return
    print(f"{label}: {len(issues)} issue(s) across {cue_count} cues")
    for issue in issues:
        print(f"- {issue}")


def print_inspection_report(path: Path, report: dict[str, object], *, json_output: bool) -> None:
    if json_output:
        print(json.dumps({"file": path.name, **report}, ensure_ascii=False, indent=2))
        return
    print(f"{path.name}:")
    print(f"- cue count: {report['cue_count']}")
    print(f"- duration ms: {report['duration_ms']}")
    print(f"- one-line cues: {report['one_line_cues']}")
    print(f"- two-line cues: {report['two_line_cues']}")
    print(f"- three-plus-line cues: {report['three_plus_line_cues']}")
    print(f"- music cues: {report['music_cues']}")
    print(f"- zh-en bilingual cues: {report['bilingual_zh_en_cues']}")
    print(f"- en-zh bilingual cues: {report['bilingual_en_zh_cues']}")
    print(f"- max English chars: {report['max_english_chars']}")
    print(f"- max Chinese chars: {report['max_chinese_chars']}")
    print(f"- line scripts: {report['line_script_counts']}")


def print_style_defaults(width: int, height: int, layout: str) -> None:
    vertical = height > width
    if vertical:
        zh_size = 42
        en_size = 36
        margin_v = 86
        outline = 1.6
    else:
        zh_size = 46
        en_size = 38
        margin_v = 92
        outline = 1.7

    print("Recommended ASS defaults")
    print(f"- Frame size: {width}x{height}")
    print(f"- Layout: {layout}")
    print("- Chinese font: Noto Sans SC / Source Han Sans SC")
    print("- English font: Arial / Helvetica Neue / similar sans")
    print("- Text color: #F8F6F0")
    print(f"- Chinese font size: {zh_size}")
    print(f"- English font size: {en_size}")
    print(f"- Outline: {outline}")
    print("- Shadow: 0.3")
    print(f"- MarginV: {margin_v}")


if __name__ == "__main__":
    main()
