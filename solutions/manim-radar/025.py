from manim import *
from manim_radar import OverflowRadarChart, RadarData

AXES = ["Speed", "Power", "Range", "Comfort", "Price", "Safety"]


class OverflowCompare(Scene):
    def construct(self):
        hero = RadarData(axes=AXES, values=[8, 6, 14, 9, 5, 8], name="Hero", color="#17B8BA", max_value=10)
        villain = RadarData(axes=AXES, values=[12, 7, 6, 5, 13, 4], name="Villain", color="#F040E0", max_value=10)
        chart = OverflowRadarChart(datasets=[hero, villain], max_value=10, radius=2.4)
        self.play(chart.burst_in())
        self.play(chart.morph_to([hero.with_values([9, 7, 16, 8, 6, 9]), villain.with_values([6, 11, 7, 6, 15, 5])]))
        self.wait()
