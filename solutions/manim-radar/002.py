from manim import *
from manim_radar import RadarChart

AXES = ["Speed", "Power", "Range", "Comfort", "Price", "Safety"]


class Morph(Scene):
    def construct(self):
        chart = RadarChart(axes=AXES, values=[8, 6, 7, 9, 5, 8])
        self.play(chart.reveal())
        self.play(chart.morph_to([5, 9, 5, 6, 9, 9], color="#FFB74D"))
        self.wait()
