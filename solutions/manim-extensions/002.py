from manim import *
from manim_extensions import WriteRandom


class RandomWrite(Scene):
    def construct(self):
        formula = MathTex("E", "=", "m", "c^2").scale(2)
        self.play(WriteRandom(formula, lag_ratio=0.3))
        self.wait()
