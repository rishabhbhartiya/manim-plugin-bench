from manim import *
from manim_radar import OverflowRadarChart

AXES = ["Speed", "Power", "Range", "Comfort", "Price", "Safety"]


class Overflow(Scene):
    def construct(self):
        chart = OverflowRadarChart(axes=AXES, values=[8, 6, 14, 9, 5, 8], max_value=10, name="Berserker", color="#F040E0")
        self.play(chart.burst_in())
        self.wait()
