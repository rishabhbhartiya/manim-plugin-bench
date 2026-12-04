from manim import *
from manim_eng import VoltageSource


class FiveVoltSource(Scene):
    def construct(self):
        source = VoltageSource(voltage=r"5\,\mathrm{V}").rotate(PI / 2).scale(2)
        self.play(Create(source))
        self.wait()
