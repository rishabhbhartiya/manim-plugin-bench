from manim import *
from manim_ec import SupplyDemandDiagram


class SmokeEc(Scene):
    def construct(self):
        diagram = SupplyDemandDiagram()
        self.play(Create(diagram))
        self.wait(0.5)
