from manim import *
from manim_sc import CONSTRUCTION_GREEN, RESULT_COLOR, EuclidScene, P, circle_circle_intersection, distance, line_line_intersection, lowermost, uppermost


class PerpBisector(EuclidScene):
    tool_travel_time = 0.4
    default_arc_time = 1.4
    default_segment_time = 0.8

    def construct(self):
        A, B = P(-1.5, 0), P(1.5, 0)
        self.mark_point(A, "A", direction=LEFT)
        self.mark_point(B, "B", direction=RIGHT)
        self.draw_segment(A, B, color=CONSTRUCTION_GREEN, stroke_width=3)
        r = distance(A, B)
        self.draw_circle(A, radius=r)
        self.draw_circle(B, radius=r)
        pts = circle_circle_intersection(A, r, B, r)
        X, Y = uppermost(pts), lowermost(pts)
        self.mark_point(X, "X")
        self.mark_point(Y, "Y", direction=DOWN)
        self.draw_segment(X, Y)
        M = line_line_intersection(A, B, X, Y)
        self.mark_point(M, "M", direction=DOWN + RIGHT, color=RESULT_COLOR)
        self.wait()
