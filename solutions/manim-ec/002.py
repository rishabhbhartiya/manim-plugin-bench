from manim import *
from manim_ec import ADASDiagram


class ADAS(Scene):
    def construct(self):
        diagram = ADASDiagram()
        self.play(Create(diagram), run_time=2)
        self.wait()
