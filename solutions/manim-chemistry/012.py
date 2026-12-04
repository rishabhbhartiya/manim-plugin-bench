from manim import *
from manim_chemistry import BohrAtom


class CarbonIsotopes(Scene):
    def construct(self):
        c12 = BohrAtom(e=6, p=6, n=6).shift(LEFT * 3.2)
        c14 = BohrAtom(e=6, p=6, n=8).shift(RIGHT * 3.2)
        labels = VGroup(Text("Carbon-12").next_to(c12, DOWN), Text("Carbon-14").next_to(c14, DOWN))
        self.play(Create(c12), Create(c14), Write(labels))
        # Same electrons, different nucleus: point at the nuclei.
        self.play(Indicate(c12.get_nuclei(), scale_factor=1.5), Indicate(c14.get_nuclei(), scale_factor=1.5))
        self.wait()
