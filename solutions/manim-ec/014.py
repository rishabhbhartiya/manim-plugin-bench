from manim import *
from manim_ec import ADASDiagram


class Growth(Scene):
    def construct(self):
        diagram = ADASDiagram()
        self.play(Create(diagram), run_time=2)
        self.play(diagram.shift_lras(7))
        self.wait(0.5)
        self.play(diagram.long_run_adjust())
        self.wait()
