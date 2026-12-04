from manim import *
from manim_hardware import HardwareDatapath


class Path(Scene):
    def construct(self):
        hw = HardwareDatapath().scale(0.7)
        self.play(FadeIn(hw))
        self.wait()
