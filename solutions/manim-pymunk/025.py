from manim import *
from manim_pymunk import *


class Car(SpaceScene):
    def construct(self):
        floor = Line(LEFT * 7, RIGHT * 7).shift(DOWN * 3)
        body = Rectangle(width=2.5, height=0.8, color=BLUE, fill_opacity=1).move_to(LEFT * 4 + DOWN * 1.6)
        back = Circle(radius=0.5, color=WHITE, fill_opacity=1).move_to(body.get_corner(DL) + RIGHT * 0.4 + DOWN * 0.4)
        front = Circle(radius=0.5, color=WHITE, fill_opacity=1).move_to(body.get_corner(DR) + LEFT * 0.4 + DOWN * 0.4)
        self.add_static_body(floor, friction=1.0)
        self.add_dynamic_body(body, density=2)
        self.add_dynamic_body(back, front, friction=1.0)
        self.add_shapes_filter(body, back, front, group=7)
        self.add_constraints(
            VPivotJoint(body, back, anchor_a_local=back.get_center() - body.get_center(), connect_line_class=None),
            VPivotJoint(body, front, anchor_a_local=front.get_center() - body.get_center(), connect_line_class=None),
            VSimpleMotor(body, back, rate=PI),
            VSimpleMotor(body, front, rate=PI),
        )
        self.wait(4)
