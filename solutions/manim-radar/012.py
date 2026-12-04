from manim import *
from manim_radar import RadarChart

AXES = ["Speed", "Power", "Range", "Comfort", "Price", "Safety"]


class Zoom(Scene):
    def construct(self):
        chart = RadarChart(axes=AXES, values=[8, 6, 7, 9, 5, 8], name="Original")
        self.play(chart.reveal())
        self.play(chart.morph_to([3, 9, 9, 2, 8, 6], name="Rebalanced", transition="zoom", run_time=1.6))
        self.wait()
