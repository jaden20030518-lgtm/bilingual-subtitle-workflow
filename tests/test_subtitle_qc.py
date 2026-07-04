from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

# Add src to path for testing
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from subtitle_qc.core import compare_tracks, inspect_cues, qc_cues
from subtitle_qc.formats import load_cues


class SubtitleQcTests(unittest.TestCase):
    def test_qc_flags_long_english_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "sample.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\nThis is a very long English subtitle line that should be flagged.\n",
                encoding="utf-8",
            )
            cues = load_cues(path)
            issues = qc_cues(cues, layout="single", max_english_chars=20, max_chinese_chars=18, tolerance_ms=120)
            self.assertTrue(any("English line is long" in issue for issue in issues))

    def test_compare_tracks_detects_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            zh = Path(tmpdir) / "zh.srt"
            en = Path(tmpdir) / "en.srt"
            zh.write_text(
                "1\n00:00:00,000 --> 00:00:01,000\n你好\n",
                encoding="utf-8",
            )
            en.write_text(
                "1\n00:00:00,250 --> 00:00:01,300\nHello\n",
                encoding="utf-8",
            )
            issues = compare_tracks(load_cues(zh), load_cues(en), tolerance_ms=120)
            self.assertTrue(any("start time drift" in issue for issue in issues))

    def test_qc_auto_layout_accepts_single_track_without_bilingual_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "single.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:01,000\nWelcome to Go See Art.\n\n"
                "2\n00:00:01,100 --> 00:00:02,000\nToday we are at China Academy of Art.\n",
                encoding="utf-8",
            )
            issues = qc_cues(
                load_cues(path),
                layout="auto",
                max_english_chars=60,
                max_chinese_chars=18,
                tolerance_ms=120,
            )
            self.assertFalse(any("does not read like" in issue for issue in issues))

    def test_inspect_counts_music_and_bilingual_cues(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "bilingual.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:01,000\n你好\nHello\n\n"
                "2\n00:00:01,200 --> 00:00:02,000\n[音乐]\n[Music]\n",
                encoding="utf-8",
            )
            report = inspect_cues(load_cues(path))
            self.assertEqual(report["cue_count"], 2)
            self.assertEqual(report["bilingual_zh_en_cues"], 2)
            self.assertEqual(report["music_cues"], 1)


if __name__ == "__main__":
    unittest.main()
