from manim import *
from manim_sc import EuclidScene, P


class Circle2(EuclidScene):
    def construct(self):
        O = P(0, 0)
        self.mark_point(O, "O")
        self.draw_circle(O, radius=2)
        self.wait()
