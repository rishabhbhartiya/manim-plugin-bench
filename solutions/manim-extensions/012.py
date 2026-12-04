from manim import *
from manim_extensions import LabelDot, PerpendicularLine, PerpendicularSign


class Foot(Scene):
    def construct(self):
        base = Line([-3, -1, 0], [3, -1, 0])
        perp = PerpendicularLine([1, 2, 0], base, color=YELLOW)
        sign = PerpendicularSign(base, perp, length=0.25)
        p = LabelDot("P", [1, 2, 0], label_pos=UP, buff=0.15)
        h = LabelDot("H", perp.foot, label_pos=DOWN, buff=0.15)
        self.play(Create(base), FadeIn(p))
        self.play(Create(perp))
        self.play(Create(sign), FadeIn(h))
        self.wait()
