from manim import *
from manim_pymunk import *


class Cup(SpaceScene):
    def construct(self):
        left = Line(LEFT * 2 + UP, LEFT * 2 + DOWN * 2)
        bottom = Line(LEFT * 2 + DOWN * 2, RIGHT * 2 + DOWN * 2)
        right = Line(RIGHT * 2 + DOWN * 2, RIGHT * 2 + UP)
        balls = [
            Circle(radius=0.2, color=BLUE, fill_opacity=1).move_to(UP * (2 + 0.5 * i) + RIGHT * (0.3 * (i % 5) - 0.6))
            for i in range(10)
        ]
        self.add_static_body(left, bottom, right)
        self.add_dynamic_body(*balls)
        self.wait(3)
