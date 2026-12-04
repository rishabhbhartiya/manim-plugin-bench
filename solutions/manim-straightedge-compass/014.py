from manim import *
from manim_sc import CONSTRUCTION_GREEN, RESULT_RED, EuclidScene, P, circle_line_intersection


class Chord(EuclidScene):
    tool_travel_time = 0.4
    default_arc_time = 1.4
    default_segment_time = 0.8

    def construct(self):
        O, A, B = P(0, 0), P(-3.5, -1.5), P(3.5, 1)
        self.mark_point(O, "O")
        self.draw_circle(O, radius=2)
        self.draw_segment(A, B, color=CONSTRUCTION_GREEN, stroke_width=3)
        X, Y = sorted(circle_line_intersection(O, 2, A, B), key=lambda q: q[0])
        self.mark_point(X, "X", direction=UP + LEFT)
        self.mark_point(Y, "Y", direction=UP + LEFT)
        self.draw_segment(X, Y, color=RESULT_RED, stroke_width=6)
        self.wait()
