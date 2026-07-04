"""Enhanced output formatting with Rich library for colorized, beautiful terminal output."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()


def print_report(
    path: Path, issues: list[str], cue_count: int, *, prefix: str | None = None
) -> None:
    """
    Print QC validation report with colorized output.

    Green for success, red for errors with issue details.
    """
    label = prefix or path.name

    if not issues:
        console.print(f"[green]✓[/green] {label}: [bold green]OK[/bold green] ({cue_count} cues)")
        return

    console.print(
        f"[red]✗[/red] {label}: [bold red]{len(issues)} issue(s)[/bold red] across {cue_count} cues"
    )
    for issue in issues:
        console.print(f"  [yellow]•[/yellow] {issue}")


def print_inspection_report(
    path: Path, report: dict[str, Any], *, json_output: bool = False
) -> None:
    """
    Print subtitle inspection report with statistics.

    Supports JSON output for machine parsing or rich table for human reading.
    """
    if json_output:
        console.print_json(json.dumps({"file": path.name, **report}, ensure_ascii=False, indent=2))
        return

    table = Table(title=f"Inspection: {path.name}", show_header=True, header_style="bold cyan")
    table.add_column("Metric", style="cyan", no_wrap=True)
    table.add_column("Value", style="green")

    table.add_row("Cue count", str(report["cue_count"]))
    table.add_row("Duration (ms)", str(report["duration_ms"]))
    table.add_row("One-line cues", str(report["one_line_cues"]))
    table.add_row("Two-line cues", str(report["two_line_cues"]))
    table.add_row("Three+ line cues", str(report["three_plus_line_cues"]))
    table.add_row("Music cues", str(report["music_cues"]))
    table.add_row("ZH-EN bilingual", str(report["bilingual_zh_en_cues"]))
    table.add_row("EN-ZH bilingual", str(report["bilingual_en_zh_cues"]))
    table.add_row("Max English chars", str(report["max_english_chars"]))
    table.add_row("Max Chinese chars", str(report["max_chinese_chars"]))
    table.add_row("Line scripts", str(report["line_script_counts"]))

    console.print(table)


def print_style_defaults(width: int, height: int, layout: str) -> None:
    """
    Print recommended ASS styling parameters.

    Adjusts font sizes and margins based on aspect ratio.
    """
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

    content = Text()
    content.append("Recommended ASS Defaults\n\n", style="bold cyan")
    content.append(f"Frame size: ", style="white")
    content.append(f"{width}x{height}\n", style="green")
    content.append(f"Layout: ", style="white")
    content.append(f"{layout}\n", style="green")
    content.append(f"Chinese font: ", style="white")
    content.append("Noto Sans SC / Source Han Sans SC\n", style="green")
    content.append(f"English font: ", style="white")
    content.append("Arial / Helvetica Neue / similar sans\n", style="green")
    content.append(f"Text color: ", style="white")
    content.append("#F8F6F0\n", style="green")
    content.append(f"Chinese font size: ", style="white")
    content.append(f"{zh_size}\n", style="green")
    content.append(f"English font size: ", style="white")
    content.append(f"{en_size}\n", style="green")
    content.append(f"Outline: ", style="white")
    content.append(f"{outline}\n", style="green")
    content.append(f"Shadow: ", style="white")
    content.append("0.3\n", style="green")
    content.append(f"MarginV: ", style="white")
    content.append(f"{margin_v}", style="green")

    panel = Panel(content, title="ASS Style Guide", border_style="cyan")
    console.print(panel)


def print_error(message: str) -> None:
    """Print error message in red."""
    console.print(f"[bold red]Error:[/bold red] {message}")


def print_warning(message: str) -> None:
    """Print warning message in yellow."""
    console.print(f"[yellow]Warning:[/yellow] {message}")


def print_success(message: str) -> None:
    """Print success message in green."""
    console.print(f"[green]✓[/green] {message}")


def print_info(message: str) -> None:
    """Print informational message."""
    console.print(f"[cyan]ℹ[/cyan] {message}")
