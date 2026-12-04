from manim import *
from manim_sc import Compass, CompassDrawArc


class RawCompass(Scene):
    def construct(self):
        compass = Compass(radius=2, center=ORIGIN)
        arc = Arc(radius=2, start_angle=0, angle=1e-6, arc_center=ORIGIN, color=BLUE)
        self.play(FadeIn(compass))
        self.add(arc)
        self.play(CompassDrawArc(compass, arc, TAU), run_time=2.5, rate_func=linear)
        self.play(FadeOut(compass))
        self.wait()
