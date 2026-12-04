from manim import *
from statanim.distributions.pmf_viz import BinomialDist, PMFVisualizer3D


class Binomial(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES, zoom=0.8)
        pmf = PMFVisualizer3D(BinomialDist(n=10, p=0.3), scene=self)
        self.play(pmf.animate_bars())
        self.wait()
