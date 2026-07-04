"""Reading speed analysis for subtitle quality assurance.

Analyzes Characters Per Second (CPS) to ensure subtitles are readable.
Industry standard reading speeds:
- English: 15-20 CPS comfortable, 21-25 CPS fast, >25 CPS too fast
- Chinese: 8-12 CPS comfortable, 13-15 CPS fast, >15 CPS too fast
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Iterable

from .core import Cue, dominant_script, visible_len


@dataclass
class ReadingSpeedIssue:
    """Represents a reading speed problem in a subtitle cue."""

    cue_index: int
    language: str
    cps: float
    duration_ms: int
    char_count: int
    severity: str  # "ok", "fast", "too_fast", "too_slow"
    recommendation: str


@dataclass
class ReadingSpeedReport:
    """Comprehensive reading speed analysis report."""

    total_cues: int
    total_duration_ms: int
    average_cps: float
    issues: list[ReadingSpeedIssue]

    # Statistics by severity
    ok_count: int
    fast_count: int
    too_fast_count: int
    too_slow_count: int

    # CPS distribution
    min_cps: float
    max_cps: float

    # Language breakdown
    english_avg_cps: float
    chinese_avg_cps: float


# Reading speed thresholds (CPS = characters per second)
ENGLISH_THRESHOLDS = {
    "comfortable_min": 15.0,
    "comfortable_max": 20.0,
    "fast_max": 25.0,
    "too_slow_min": 5.0,
}

CHINESE_THRESHOLDS = {
    "comfortable_min": 8.0,
    "comfortable_max": 12.0,
    "fast_max": 15.0,
    "too_slow_min": 4.0,
}


def calculate_cps(cue: Cue, language: str | None = None) -> float:
    """
    Calculate characters per second for a subtitle cue.

    Args:
        cue: The subtitle cue to analyze
        language: Optional language override. If None, auto-detects from content.

    Returns:
        CPS value (characters per second)
    """
    duration_sec = (cue.end_ms - cue.start_ms) / 1000.0

    if duration_sec <= 0:
        return 0.0

    # Count visible characters (excluding whitespace and tags)
    total_chars = sum(visible_len(line) for line in cue.lines)

    return total_chars / duration_sec


def assess_reading_speed(
    cue: Cue,
    *,
    english_thresholds: dict[str, float] | None = None,
    chinese_thresholds: dict[str, float] | None = None,
) -> ReadingSpeedIssue | None:
    """
    Assess if a cue's reading speed is appropriate.

    Returns ReadingSpeedIssue if there's a problem, None if speed is acceptable.
    """
    if english_thresholds is None:
        english_thresholds = ENGLISH_THRESHOLDS
    if chinese_thresholds is None:
        chinese_thresholds = CHINESE_THRESHOLDS

    # Determine primary language for this cue
    combined_text = " ".join(cue.lines)
    language = dominant_script(combined_text)

    # Skip non-text cues
    if language == "other":
        return None

    # Calculate CPS
    cps = calculate_cps(cue, language)
    duration_ms = cue.end_ms - cue.start_ms
    char_count = sum(visible_len(line) for line in cue.lines)

    # Apply language-specific thresholds
    if language == "en":
        thresholds = english_thresholds
        lang_name = "English"
    elif language == "zh":
        thresholds = chinese_thresholds
        lang_name = "Chinese"
    else:  # mixed
        # Use more lenient English thresholds for mixed content
        thresholds = english_thresholds
        lang_name = "Mixed"

    # Assess severity
    severity = "ok"
    recommendation = ""

    if cps < thresholds["too_slow_min"]:
        severity = "too_slow"
        recommendation = (
            f"Cue appears for {duration_ms}ms with only {char_count} chars. "
            f"Consider shortening display time to {int(char_count / thresholds['comfortable_min'] * 1000)}ms "
            f"or adding more content."
        )
    elif cps > thresholds["fast_max"]:
        severity = "too_fast"
        target_duration = int(char_count / thresholds["comfortable_max"] * 1000)
        chars_to_remove = int((cps - thresholds["comfortable_max"]) * (duration_ms / 1000))
        recommendation = (
            f"Readers need {target_duration}ms to comfortably read {char_count} chars. "
            f"Either extend timing by {target_duration - duration_ms}ms "
            f"or reduce text by ~{chars_to_remove} characters."
        )
    elif cps > thresholds["comfortable_max"]:
        severity = "fast"
        recommendation = (
            f"Slightly fast but readable. Consider extending timing by "
            f"~{int((cps - thresholds['comfortable_max']) / thresholds['comfortable_max'] * duration_ms)}ms "
            f"for comfortable reading."
        )

    if severity != "ok":
        return ReadingSpeedIssue(
            cue_index=cue.index,
            language=lang_name,
            cps=round(cps, 2),
            duration_ms=duration_ms,
            char_count=char_count,
            severity=severity,
            recommendation=recommendation,
        )

    return None


def analyze_reading_speed(
    cues: Iterable[Cue],
    *,
    english_thresholds: dict[str, float] | None = None,
    chinese_thresholds: dict[str, float] | None = None,
) -> ReadingSpeedReport:
    """
    Perform comprehensive reading speed analysis on subtitle file.

    Returns detailed report with issues, statistics, and recommendations.
    """
    cue_list = list(cues)
    issues: list[ReadingSpeedIssue] = []

    # Collect all CPS values for statistics
    all_cps: list[float] = []
    english_cps: list[float] = []
    chinese_cps: list[float] = []

    ok_count = 0
    fast_count = 0
    too_fast_count = 0
    too_slow_count = 0

    for cue in cue_list:
        combined_text = " ".join(cue.lines)
        language = dominant_script(combined_text)

        if language == "other":
            continue

        cps = calculate_cps(cue, language)
        all_cps.append(cps)

        if language == "en":
            english_cps.append(cps)
        elif language == "zh":
            chinese_cps.append(cps)

        issue = assess_reading_speed(
            cue, english_thresholds=english_thresholds, chinese_thresholds=chinese_thresholds
        )

        if issue:
            issues.append(issue)
            if issue.severity == "fast":
                fast_count += 1
            elif issue.severity == "too_fast":
                too_fast_count += 1
            elif issue.severity == "too_slow":
                too_slow_count += 1
        else:
            ok_count += 1

    # Calculate statistics
    total_duration = sum(cue.end_ms - cue.start_ms for cue in cue_list)
    avg_cps = sum(all_cps) / len(all_cps) if all_cps else 0.0
    min_cps = min(all_cps) if all_cps else 0.0
    max_cps = max(all_cps) if all_cps else 0.0

    english_avg = sum(english_cps) / len(english_cps) if english_cps else 0.0
    chinese_avg = sum(chinese_cps) / len(chinese_cps) if chinese_cps else 0.0

    return ReadingSpeedReport(
        total_cues=len(cue_list),
        total_duration_ms=total_duration,
        average_cps=round(avg_cps, 2),
        issues=issues,
        ok_count=ok_count,
        fast_count=fast_count,
        too_fast_count=too_fast_count,
        too_slow_count=too_slow_count,
        min_cps=round(min_cps, 2),
        max_cps=round(max_cps, 2),
        english_avg_cps=round(english_avg, 2),
        chinese_avg_cps=round(chinese_avg, 2),
    )


def reading_speed_report_to_dict(report: ReadingSpeedReport) -> dict:
    """Convert reading speed report to dictionary for JSON export."""
    return {
        "summary": {
            "total_cues": report.total_cues,
            "total_duration_ms": report.total_duration_ms,
            "average_cps": report.average_cps,
            "min_cps": report.min_cps,
            "max_cps": report.max_cps,
        },
        "by_language": {
            "english_avg_cps": report.english_avg_cps,
            "chinese_avg_cps": report.chinese_avg_cps,
        },
        "severity_counts": {
            "ok": report.ok_count,
            "fast": report.fast_count,
            "too_fast": report.too_fast_count,
            "too_slow": report.too_slow_count,
        },
        "issues": [
            {
                "cue": issue.cue_index,
                "language": issue.language,
                "cps": issue.cps,
                "duration_ms": issue.duration_ms,
                "chars": issue.char_count,
                "severity": issue.severity,
                "recommendation": issue.recommendation,
            }
            for issue in report.issues
        ],
    }
