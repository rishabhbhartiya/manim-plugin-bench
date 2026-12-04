from manim import *
from manim_pymunk import *


class ThreeBalls(SpaceScene):
    def construct(self):
        floor = Line(LEFT * 6, RIGHT * 6).shift(DOWN * 3)
        balls = [
            Circle(radius=0.3, color=c, fill_opacity=1).move_to(RIGHT * x + UP * 2)
            for x, c in [(-2, RED), (0, GREEN), (2, BLUE)]
        ]
        self.add_static_body(floor)
        self.add_dynamic_body(*balls, elasticity=0.9)
        self.wait(3)
