from manim import *
from manim_ec import SolowDiagram


class Golden(Scene):
    def construct(self):
        diagram = SolowDiagram(show_production=False)
        self.play(Create(diagram), run_time=2)
        self.play(diagram.show_golden_rule())
        self.wait()
