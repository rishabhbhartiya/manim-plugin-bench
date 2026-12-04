from manim import *
from statanim.distributions.normal3d import NormalCurve3D


class Rule(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES, zoom=0.8)
        bell = NormalCurve3D(mu=0, sigma=1, z_scale=2.5, scene=self)
        self.add(bell)
        bell.add_zscore_ruler(scene=self)
        self.play(FadeIn(bell.zscore_group))
        self.play(bell.animate_rule_68_95_99(scene=self, sequential=True))
        self.wait()
