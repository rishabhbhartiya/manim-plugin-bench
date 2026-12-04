from manim import *
from manim_dsa import MArray


class SmokeDSA(Scene):
    def construct(self):
        arr = MArray([3, 1, 4, 1, 5])
        self.play(Create(arr))
        self.wait(0.5)
