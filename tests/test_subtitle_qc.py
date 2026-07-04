from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

# Add src to path for testing
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from subtitle_qc.core import (
    compare_tracks,
    dominant_script,
    infer_layout,
    inspect_cues,
    is_music_cue,
    qc_cues,
    visible_len,
)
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
            issues = qc_cues(
                cues, layout="single", max_english_chars=20, max_chinese_chars=18, tolerance_ms=120
            )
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

    # New tests for better coverage
    def test_dominant_script_detects_chinese(self) -> None:
        self.assertEqual(dominant_script("你好世界"), "zh")
        self.assertEqual(dominant_script("中文字幕"), "zh")

    def test_dominant_script_detects_english(self) -> None:
        self.assertEqual(dominant_script("Hello World"), "en")
        self.assertEqual(dominant_script("English subtitle"), "en")

    def test_dominant_script_handles_empty(self) -> None:
        self.assertEqual(dominant_script(""), "other")
        self.assertEqual(dominant_script("123 456"), "other")

    def test_visible_len_excludes_whitespace(self) -> None:
        self.assertEqual(visible_len("Hello World"), 10)
        self.assertEqual(visible_len("Hello   World"), 10)
        self.assertEqual(visible_len("  Hello  "), 5)

    def test_is_music_cue_recognizes_variations(self) -> None:
        self.assertTrue(is_music_cue(["[Music]"]))
        self.assertTrue(is_music_cue(["[音乐]"]))
        self.assertTrue(is_music_cue(["Music"]))
        self.assertTrue(is_music_cue(["[Music]", "[音乐]"]))
        self.assertFalse(is_music_cue(["Hello"]))
        self.assertFalse(is_music_cue([]))

    def test_infer_layout_zh_en(self) -> None:
        self.assertEqual(infer_layout(["你好", "Hello"]), "bilingual-zh-en")

    def test_infer_layout_en_zh(self) -> None:
        self.assertEqual(infer_layout(["Hello", "你好"]), "bilingual-en-zh")

    def test_infer_layout_single_line(self) -> None:
        self.assertEqual(infer_layout(["Hello"]), "single")

    def test_infer_layout_three_lines(self) -> None:
        self.assertEqual(infer_layout(["Hello", "你好", "World"]), "single")

    def test_qc_detects_timing_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "overlap.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\nFirst\n\n"
                "2\n00:00:01,500 --> 00:00:03,000\nSecond\n",
                encoding="utf-8",
            )
            cues = load_cues(path)
            issues = qc_cues(
                cues, layout="single", max_english_chars=42, max_chinese_chars=18, tolerance_ms=120
            )
            self.assertTrue(any("overlaps previous cue" in issue for issue in issues))

    def test_qc_detects_empty_cues(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "empty.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\n\n",
                encoding="utf-8",
            )
            cues = load_cues(path)
            issues = qc_cues(
                cues, layout="single", max_english_chars=42, max_chinese_chars=18, tolerance_ms=120
            )
            self.assertTrue(any("empty text block" in issue for issue in issues))

    def test_qc_validates_bilingual_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "wrong_layout.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\nHello\n你好\n",
                encoding="utf-8",
            )
            cues = load_cues(path)
            issues = qc_cues(
                cues,
                layout="bilingual-zh-en",
                max_english_chars=42,
                max_chinese_chars=18,
                tolerance_ms=120,
            )
            self.assertTrue(any("does not read like Chinese" in issue for issue in issues))

    def test_compare_tracks_detects_cue_count_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            zh = Path(tmpdir) / "zh.srt"
            en = Path(tmpdir) / "en.srt"
            zh.write_text(
                "1\n00:00:00,000 --> 00:00:01,000\n你好\n",
                encoding="utf-8",
            )
            en.write_text(
                "1\n00:00:00,000 --> 00:00:01,000\nHello\n\n"
                "2\n00:00:01,100 --> 00:00:02,000\nWorld\n",
                encoding="utf-8",
            )
            issues = compare_tracks(load_cues(zh), load_cues(en), tolerance_ms=120)
            self.assertTrue(any("cue count mismatch" in issue for issue in issues))

    def test_qc_long_chinese_line(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "long_chinese.srt"
            path.write_text(
                "1\n00:00:00,000 --> 00:00:02,000\n这是一个非常非常非常长的中文字幕\n",
                encoding="utf-8",
            )
            cues = load_cues(path)
            issues = qc_cues(
                cues, layout="single", max_english_chars=42, max_chinese_chars=10, tolerance_ms=120
            )
            self.assertTrue(any("Chinese line is long" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()
