from manim import *
from manim_pymunk import SpaceScene


class SmokePymunk(SpaceScene):
    def construct(self):
        ground = Line(LEFT * 5, RIGHT * 5).shift(DOWN * 3)
        ball = Circle(radius=0.4, fill_opacity=1).shift(UP * 2)
        self.add_static_body(ground)
        self.add_dynamic_body(ball)
        self.wait(1.5)
