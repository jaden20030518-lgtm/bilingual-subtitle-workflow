"""Configuration management for subtitle-qc."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class Config:
    """Configuration container with defaults and file loading."""

    def __init__(self) -> None:
        """Initialize with default values."""
        self.max_english_chars: int = 42
        self.max_chinese_chars: int = 18
        self.tolerance_ms: int = 120
        self.layout: str = "auto"
        self.verbose: bool = False
        self.color: bool = True

    @classmethod
    def load(cls) -> Config:
        """
        Load configuration from file with precedence order.

        Search order:
        1. .subtitle_qc.yml in current directory (project config)
        2. ~/.subtitle_qc.yml in home directory (user config)
        3. Built-in defaults
        """
        config = cls()

        # Try user config
        user_config = Path.home() / ".subtitle_qc.yml"
        if user_config.exists():
            config._load_from_file(user_config)

        # Try project config (overrides user config)
        project_config = Path.cwd() / ".subtitle_qc.yml"
        if project_config.exists():
            config._load_from_file(project_config)

        return config

    def _load_from_file(self, path: Path) -> None:
        """Load configuration values from YAML file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                if not isinstance(data, dict):
                    return

                # Load character limits
                if "max_english_chars" in data:
                    self.max_english_chars = int(data["max_english_chars"])
                if "max_chinese_chars" in data:
                    self.max_chinese_chars = int(data["max_chinese_chars"])

                # Load timing tolerance
                if "tolerance_ms" in data:
                    self.tolerance_ms = int(data["tolerance_ms"])

                # Load layout preference
                if "layout" in data:
                    self.layout = str(data["layout"])

                # Load output preferences
                if "verbose" in data:
                    self.verbose = bool(data["verbose"])
                if "color" in data:
                    self.color = bool(data["color"])

        except (yaml.YAMLError, ValueError, OSError):
            # Silently ignore config file errors, use defaults
            pass

    def update_from_args(self, **kwargs: Any) -> None:
        """Update configuration from command-line arguments (highest precedence)."""
        for key, value in kwargs.items():
            if value is not None and hasattr(self, key):
                setattr(self, key, value)

    def to_dict(self) -> dict[str, Any]:
        """Export configuration as dictionary."""
        return {
            "max_english_chars": self.max_english_chars,
            "max_chinese_chars": self.max_chinese_chars,
            "tolerance_ms": self.tolerance_ms,
            "layout": self.layout,
            "verbose": self.verbose,
            "color": self.color,
        }
