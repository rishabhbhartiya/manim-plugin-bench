from manim import *
from manim_sc import CONSTRUCTION_GREEN, EuclidScene, P, angle_of, circle_circle_intersection, lowermost, uppermost


class Square(EuclidScene):
    tool_travel_time = 0.4
    default_arc_time = 1.4
    default_segment_time = 0.8

    def construct(self):
        O, r, R = P(0, 0), 2.2, 3.2
        self.mark_point(O, "O", direction=DOWN + RIGHT)
        self.draw_circle(O, radius=r)
        A, C = P(-r, 0), P(r, 0)
        self.mark_point(A, "A", direction=LEFT)
        self.mark_point(C, "C", direction=RIGHT)
        self.draw_segment(A, C, color=CONSTRUCTION_GREEN, stroke_width=3)
        pts = circle_circle_intersection(A, R, C, R)
        X, Y = uppermost(pts), lowermost(pts)
        for c in (A, C):
            for target in (X, Y):
                a = angle_of(c, target)
                self.draw_arc(c, R, start_angle=a - 0.2, angle=0.4)
        self.draw_segment(X, Y, color=CONSTRUCTION_GREEN, stroke_width=3)
        B, D = P(0, r), P(0, -r)
        self.mark_point(B, "B", direction=UP + RIGHT)
        self.mark_point(D, "D", direction=DOWN + RIGHT)
        for p1, p2 in ((A, B), (B, C), (C, D), (D, A)):
            self.draw_segment(p1, p2, keep_ruler=True)
        self.retire_ruler()
        self.wait()
