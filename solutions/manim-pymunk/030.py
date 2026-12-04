from manim import *
from manim_pymunk import *


class Seesaw(SpaceScene):
    def construct(self):
        floor = Line(LEFT * 7, RIGHT * 7).shift(DOWN * 3)
        stand = Polygon(DOWN * 3 + LEFT * 0.8, DOWN * 3 + RIGHT * 0.8, DOWN * 2, color=GRAY, fill_opacity=1)
        pivot = Dot(DOWN * 2, color=RED)
        plank = Rectangle(width=6, height=0.2, color=WHITE, fill_opacity=1).move_to(DOWN * 2).rotate(-0.3)
        ball = Circle(radius=0.25, color=BLUE, fill_opacity=1).move_to(plank.get_right() + LEFT * 0.5 + UP * 0.4)
        weight = Square(0.8, color=RED, fill_opacity=1).move_to(LEFT * 2.6 + UP * 2.5)
        self.add(stand)  # decoration only; the pivot dot carries the plank
        self.add_static_body(floor, pivot)
        self.add_dynamic_body(plank, ball)
        self.add_dynamic_body(weight, density=8)
        self.add_shapes_filter(pivot, plank, group=3)
        self.add_constraints(VPivotJoint(pivot, plank))
        self.wait(4)
