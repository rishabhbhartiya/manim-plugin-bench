from manim import *
from manim_sc import EuclidScene


class SmokeCompass(EuclidScene):
    def construct(self):
        a, b = LEFT * 2, RIGHT * 2
        self.add(Dot(a), Dot(b))
        self.play(Create(Line(a, b)))
        self.wait(0.5)
