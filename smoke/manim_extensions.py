from manim import *
from manim_extensions.physics import Pendulum


class SmokeExtensions(Scene):
    def construct(self):
        pendulum = Pendulum(length=3, initial_theta=0.4)
        self.add(pendulum)
        self.wait(1)
