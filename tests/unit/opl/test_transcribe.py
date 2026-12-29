"""Keep readable caption boundaries independent of transcript turns."""

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plugins/opl/skills/transcribe/scripts"))
import transcribe


def word(start, end, text, probability=1):
    return {"start": start, "end": end, "word": text, "probability": probability}


def render(segments, intervals=()):
    warnings = StringIO()
    with redirect_stderr(warnings):
        words = list(transcribe.annotated_words(segments, intervals))
        srt = transcribe.subtitles(words, intervals)
    return transcribe.turns(words), srt, warnings.getvalue()


class CaptionTests(unittest.TestCase):
    def test_long_turn_preserves_words_and_uses_measured_boundaries(self):
        words = [word(i / 2, (i + 1) / 2, " example") for i in range(28)]
        turns, srt, _ = render([{"words": words}])
        self.assertEqual(turns, [{"start": 0, "end": 14, "text": " example" * 28, "speaker": None}])
        cues = srt.strip().split("\n\n")
        self.assertGreater(len(cues), 2)
        self.assertEqual(srt.count("example"), 28)
        times = {transcribe.timestamp(i / 2, True) for i in range(29)}
        for cue in cues:
            _, timing, *lines = cue.splitlines()
            self.assertTrue(set(timing.split(" --> ")) <= times)
            self.assertLessEqual(len(lines), 2)
            self.assertLessEqual(max(map(len, lines)), 42)

    def test_pause_speaker_change_and_uncertainty(self):
        words = [
            word(0, 1, "Hello"),
            word(1.8, 3, " there.", 0.3),
            word(3, 4, " Yes"),
            word(4, 5, " Maybe"),
        ]
        intervals = [
            {"start": 0, "end": 3, "speaker": 0},
            {"start": 3, "end": 5, "speaker": 1},
            {"start": 4, "end": 5, "speaker": 0},
        ]
        turns, srt, _ = render([{"words": words}], intervals)
        self.assertEqual([row["speaker"] for row in turns], [1, 2, None])
        self.assertEqual(turns[0]["text"], "Hello [there.?]")
        self.assertEqual(srt.split("\n\n"), [
            "1\n00:00:00,000 --> 00:00:01,000\nSpeaker 1: Hello",
            "2\n00:00:01,800 --> 00:00:03,000\nSpeaker 1: [there.?]",
            "3\n00:00:03,000 --> 00:00:04,000\nSpeaker 2: Yes",
            "4\n00:00:04,000 --> 00:00:05,000\nSpeaker unclear: Maybe\n",
        ])

    def test_missing_timing_keeps_whole_segment(self):
        segments = [
            {"start": 0, "end": 8, "text": "A sentence without word times.", "words": []},
            {"start": 8, "end": 10, "text": "Another sentence", "words": [
                word(8, 9, "Another"), word(None, 10, " sentence", 0.2)
            ]},
        ]
        _, srt, warnings = render(segments)
        self.assertEqual(srt.count(" --> "), 2)
        self.assertIn("00:00:00,000 --> 00:00:08,000\nA sentence without word times.", srt)
        self.assertIn("00:00:08,000 --> 00:00:10,000\nAnother [sentence?]", srt)
        self.assertEqual(warnings.count("segment-level cue"), 2)
        self.assertIn("duration 8s", warnings)

    def test_readability_warnings_preserve_timing(self):
        segments = [
            {"start": 0, "end": 0.4, "text": "x" * 43, "words": []},
            {"start": 0.35, "end": 1.5, "text": "Overlap", "words": []},
            {"start": 1.55, "end": 3, "text": "Short gap", "words": []},
        ]
        _, srt, warnings = render(segments)
        self.assertIn("00:00:00,350 --> 00:00:01,500", srt)
        self.assertIn("00:00:01,550 --> 00:00:03,000", srt)
        for warning in ("duration 0.4s", "reading speed", "line exceeds", "overlap 50ms",
                        "short gap 50ms"):
            self.assertIn(warning, warnings)


if __name__ == "__main__":
    unittest.main()
