from manim import *
from manim_extensions import LabelDot


class Triangle3(Scene):
    def construct(self):
        a = LabelDot("A", [-2, -1, 0], label_pos=DOWN, buff=0.15)
        b = LabelDot("B", [2, -1, 0], label_pos=DOWN, buff=0.15)
        c = LabelDot("C", [0, 2, 0], label_pos=UP, buff=0.15)
        sides = VGroup(
            Line([-2, -1, 0], [2, -1, 0]),
            Line([2, -1, 0], [0, 2, 0]),
            Line([0, 2, 0], [-2, -1, 0]),
        )
        self.play(Create(sides))
        self.play(FadeIn(a), FadeIn(b), FadeIn(c))
        self.wait()
