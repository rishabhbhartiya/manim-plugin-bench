from manim import *
from statanim.animations.flip_roll import DiceSumAccumulator


class DiceSum(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-50 * DEGREES)
        accum = DiceSumAccumulator(n_dice=2, n_faces=6, n_trials=500, chart_x=0.0, z_scale=0.75, scene=self)
        self.add(accum)
        accum.run_accumulation(self, n_visible=40, run_time_per=0.08, show_normal_after=False)
        self.wait()
