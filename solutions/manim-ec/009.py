from manim import *
from manim_ec import ADASDiagram


class DemandShock(Scene):
    def construct(self):
        diagram = ADASDiagram()
        self.play(Create(diagram), run_time=2)
        for anim in diagram.positive_demand_shock(m=30, show_arrows=True):
            self.play(anim)
            self.wait(0.5)
        self.wait()
