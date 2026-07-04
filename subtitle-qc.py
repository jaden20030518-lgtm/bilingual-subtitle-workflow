#!/usr/bin/env python3
"""Wrapper script for development - allows running subtitle-qc before pip install."""

import sys
from pathlib import Path

# Add src to path for development
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from subtitle_qc.cli import main

if __name__ == "__main__":
    main()
