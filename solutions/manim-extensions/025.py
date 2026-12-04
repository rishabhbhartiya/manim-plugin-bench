from manim import *
from manim_extensions import LabelDot, TangentPoint


class Tangent(Scene):
    def construct(self):
        p1, p2 = [-1, 2, 0], [1, 1.5, 0]
        line = Line([-4, -1, 0], [4, -1, 0], color=BLUE)
        t = TangentPoint(p1, p2, line.get_start(), line.get_end())
        circle = Circle.from_three_points(p1, p2, t, color=RED)
        radius = DashedLine(circle.get_center(), t, color=YELLOW)
        self.play(Create(line), FadeIn(Dot(p1), Dot(p2)))
        self.play(Create(circle))
        self.play(Create(radius), FadeIn(LabelDot("T", t, label_pos=DOWN, buff=0.15)))
        self.wait()
