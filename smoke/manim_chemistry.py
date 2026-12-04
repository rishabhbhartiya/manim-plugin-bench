from manim import *
from manim_chemistry import BohrAtom, ChemicalFormula


class SmokeChemistry(Scene):
    def construct(self):
        atom = BohrAtom(e=6, p=6, n=6).shift(LEFT * 3)
        water = ChemicalFormula("H_2O").shift(RIGHT * 3)
        self.play(FadeIn(atom), Write(water))
        self.wait(0.5)
