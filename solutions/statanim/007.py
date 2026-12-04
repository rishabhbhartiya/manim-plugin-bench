from manim import *
from statanim.ui.ticker import Ticker3D


class Count(Scene):
    def construct(self):
        ticker = Ticker3D(0.0, label="mean")
        self.play(FadeIn(ticker))
        self.play(ticker.count_to(3.14))
        self.wait()
