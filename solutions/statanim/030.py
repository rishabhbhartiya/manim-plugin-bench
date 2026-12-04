from manim import *
from statanim.probability.venn3d import VennData2, VennDiagram3D
from statanim.ui.ticker import Ticker3D


class Conditional(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=60 * DEGREES, theta=-45 * DEGREES, zoom=0.8)
        data = VennData2(p_a=0.40, p_b=0.35, p_ab=0.15)
        venn = VennDiagram3D.two_set(data)
        self.play(venn.animate_grow_circles())
        self.play(venn.animate_condition_on("B"))
        ticker = Ticker3D(0.0, label="P(A|B)").to_corner(UR)
        self.add_fixed_in_frame_mobjects(ticker)
        self.play(FadeIn(ticker))
        self.play(ticker.count_to(data.p_ab / data.p_b))
        self.wait()
