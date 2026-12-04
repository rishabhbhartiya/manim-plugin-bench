from manim import *
from manim_pymunk import *


class Gears(SpaceScene):
    def construct(self):
        d1, d2 = Dot(LEFT * 1.6), Dot(RIGHT * 1.6)
        g1 = Gear(num_teeth=12, radius=1).move_to(d1)
        g2 = Gear(num_teeth=12, radius=1, color=RED).move_to(d2)
        self.add_static_body(d1, d2)
        self.add_dynamic_body(g1, angular_velocity=PI)
        self.add_dynamic_body(g2)
        self.add_shapes_filter(d1, d2, g1, g2, group=1)
        self.add_constraints(VPinJoint(d1, g1), VPinJoint(d2, g2), VGearJoint(g1, g2, ratio=-1))
        self.wait(3)
