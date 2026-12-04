from manim import *
from manim_radar import RadarChart, RadarConfig

AXES = ["Speed", "Power", "Range", "Comfort", "Price", "Safety"]


class Config(Scene):
    def construct(self):
        cfg = RadarConfig(radius=2.4, levels=4, sweep=False, rainbow_edges=False)
        chart = RadarChart(axes=AXES, values=[6, 8, 7, 5, 9, 7], config=cfg)
        self.play(chart.reveal())
        self.wait()
