from manim import *
from manim_pymunk import *


class Conveyor(SpaceScene):
    def construct(self):
        belt = Line(LEFT * 5, RIGHT * 5, color=GRAY, stroke_width=12).shift(DOWN * 2)
        box = Square(0.6, color=YELLOW, fill_opacity=1).move_to(LEFT * 3 + DOWN)
        self.add_static_body(belt, surface_velocity=(3, 0))
        self.add_dynamic_body(box)
        self.wait(4)
