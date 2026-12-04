from manim import *
from manim_radar import DeepSpace, RadarChart

AXES = ["Speed", "Power", "Range", "Comfort", "Price", "Safety"]


class Stars(Scene):
    def construct(self):
        chart = RadarChart(axes=AXES, values=[8, 6, 7, 9, 5, 8])
        self.add(DeepSpace().link(chart))
        self.play(chart.reveal())
        self.wait()
