from manim import *
from manim_eng import Capacitor


class LabelledCapacitor(Scene):
    def construct(self):
        c = Capacitor(label="C", annotation=r"10\,\mu\mathrm{F}").scale(2)
        self.play(Create(c))
        self.wait()
