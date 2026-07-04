"""Command-line interface for subtitle-qc."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .config import Config
from .core import compare_tracks, inspect_cues, qc_cues
from .formats import load_cues
from .output import (
    print_inspection_report,
    print_reading_speed_report,
    print_report,
    print_style_defaults,
)
from .reading_speed import analyze_reading_speed


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Professional bilingual subtitle quality assurance tool.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"subtitle-qc {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    # QC command
    qc = sub.add_parser("qc", help="Check a single subtitle file for quality issues.")
    qc.add_argument("file", help="Path to .srt or .ass file")
    qc.add_argument(
        "--layout",
        choices=("auto", "single", "bilingual-zh-en", "bilingual-en-zh"),
        default=None,
        help="Expected subtitle layout (default: auto-detect)",
    )
    qc.add_argument(
        "--max-english-chars",
        type=int,
        default=None,
        help="Maximum English characters per line (default: 42)",
    )
    qc.add_argument(
        "--max-chinese-chars",
        type=int,
        default=None,
        help="Maximum Chinese characters per line (default: 18)",
    )
    qc.add_argument(
        "--tolerance-ms",
        type=int,
        default=None,
        help="Timing overlap tolerance in milliseconds (default: 120)",
    )

    # Inspect command
    inspect = sub.add_parser(
        "inspect", help="Inspect subtitle structure and analyze line patterns."
    )
    inspect.add_argument("file", help="Path to .srt or .ass file")
    inspect.add_argument(
        "--json", action="store_true", dest="json_output", help="Output as JSON"
    )

    # Compare command
    compare = sub.add_parser(
        "compare", help="Compare timing between Chinese and English subtitle tracks."
    )
    compare.add_argument("zh_file", help="Path to the Chinese track")
    compare.add_argument("en_file", help="Path to the English track")
    compare.add_argument(
        "--tolerance-ms",
        type=int,
        default=None,
        help="Timing drift tolerance in milliseconds (default: 120)",
    )

    # Style command
    style = sub.add_parser("style", help="Print recommended ASS style defaults.")
    style.add_argument("--width", type=int, default=1920, help="Video width (default: 1920)")
    style.add_argument("--height", type=int, default=1080, help="Video height (default: 1080)")
    style.add_argument(
        "--layout",
        choices=("bilingual-zh-en", "bilingual-en-zh"),
        default="bilingual-zh-en",
        help="Bilingual layout style (default: bilingual-zh-en)",
    )

    # Speed command
    speed = sub.add_parser(
        "speed", help="Analyze reading speed (characters per second) for subtitles."
    )
    speed.add_argument("file", help="Path to .srt or .ass file")
    speed.add_argument(
        "--json", action="store_true", dest="json_output", help="Output as JSON"
    )

    return parser.parse_args()


def main() -> None:
    """Main entry point for subtitle-qc CLI."""
    args = parse_args()

    # Load configuration
    config = Config.load()

    if args.command == "qc":
        # Update config from CLI args
        config.update_from_args(
            layout=args.layout,
            max_english_chars=args.max_english_chars,
            max_chinese_chars=args.max_chinese_chars,
            tolerance_ms=args.tolerance_ms,
        )

        # Load and validate
        cues = load_cues(Path(args.file))
        issues = qc_cues(
            cues,
            layout=config.layout,
            max_english_chars=config.max_english_chars,
            max_chinese_chars=config.max_chinese_chars,
            tolerance_ms=config.tolerance_ms,
        )
        print_report(Path(args.file), issues, len(cues))
        sys.exit(1 if issues else 0)

    elif args.command == "inspect":
        cues = load_cues(Path(args.file))
        report = inspect_cues(cues)
        print_inspection_report(Path(args.file), report, json_output=args.json_output)

    elif args.command == "compare":
        # Update config from CLI args
        config.update_from_args(tolerance_ms=args.tolerance_ms)

        zh_cues = load_cues(Path(args.zh_file))
        en_cues = load_cues(Path(args.en_file))
        issues = compare_tracks(zh_cues, en_cues, tolerance_ms=config.tolerance_ms)
        print_report(
            Path(args.zh_file),
            issues,
            min(len(zh_cues), len(en_cues)),
            prefix=f"{Path(args.zh_file).name} vs {Path(args.en_file).name}",
        )
        sys.exit(1 if issues else 0)

    elif args.command == "style":
        print_style_defaults(args.width, args.height, args.layout)

    elif args.command == "speed":
        cues = load_cues(Path(args.file))
        report = analyze_reading_speed(cues)
        print_reading_speed_report(Path(args.file), report, json_output=args.json_output)


if __name__ == "__main__":
    main()
