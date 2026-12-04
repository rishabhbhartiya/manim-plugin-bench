from manim import *
from manim_pymunk import *


class FallingApple(SpaceScene):
    def construct(self):
        floor = Line(LEFT * 6, RIGHT * 6).shift(DOWN * 3)
        apple = Apple().scale(1.5).set_fill(RED, opacity=1).set_stroke(RED).shift(UP * 2)
        self.add_static_body(floor)
        self.add_dynamic_body(apple)
        self.wait(3)
