from manim import *
from manim_chemistry import BohrAtom, MElementObject


class MagnesiumCard(Scene):
    def construct(self):
        tile = MElementObject(atomic_number=12, atomic_mass=24.305, element_name="Magnesium",
                              element_symbol="Mg", fill_colors=(WHITE, GREEN)).scale(1.6).shift(LEFT * 4)
        atom = BohrAtom(e=12, p=12, n=12).scale(0.75).shift(RIGHT * 2.2)
        arrow = Arrow(tile.get_right(), atom.get_left(), buff=0.3)
        self.play(FadeIn(tile))
        self.play(GrowArrow(arrow))
        self.play(Create(atom))
        self.wait()
