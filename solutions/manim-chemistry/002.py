from manim import *
from manim_chemistry import NamedFormula


class TableSalt(Scene):
    def construct(self):
        salt = NamedFormula("Sodium", "Chloride", "NaCl", metal_color=ORANGE, non_metal_color=GREEN).scale(1.5)
        self.play(Write(salt))
        self.wait()
