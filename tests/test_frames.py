"""Sanity tests for the v2 frame check: good, blank and cut-off scenes."""
import tempfile
from pathlib import Path

from harness.frames import frame_report
from harness.render import render_code

GOOD = "from manim import *\nclass S(Scene):\n    def construct(self):\n        self.play(Create(Circle()))\n        self.wait()\n"
BLANK = "from manim import *\nclass S(Scene):\n    def construct(self):\n        self.wait(2)\n"
CUT = "from manim import *\nclass S(Scene):\n    def construct(self):\n        self.play(FadeIn(Square(side_length=3, fill_opacity=1).shift(RIGHT * 6.5)))\n        self.wait()\n"


def _report(code):
    with tempfile.TemporaryDirectory() as d:
        r = render_code(code, keep_dir=Path(d))
        assert r.ok, r.error_message
        return frame_report(r.video_path, r.duration_s)


def test_good():
    r = _report(GOOD)
    assert r["not_blank"] and r["in_frame"]


def test_blank():
    assert not _report(BLANK)["not_blank"]


def test_cut_off():
    r = _report(CUT)
    assert r["not_blank"] and not r["in_frame"]
