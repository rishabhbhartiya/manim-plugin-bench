from manim import *
from manim_radar import RadarChart, RadarData

AXES = ["Reasoning", "Coding", "Speed", "Cost", "Openness"]


class Three(Scene):
    def construct(self):
        sets = [
            RadarData(axes=AXES, values=[9, 8, 6, 7, 5], name="GPT", max_value=10),
            RadarData(axes=AXES, values=[7, 7, 8, 8, 8], name="Llama", max_value=10),
            RadarData(axes=AXES, values=[8, 9, 7, 6, 7], name="Mistral", max_value=10),
        ]
        chart = RadarChart(datasets=sets, radius=2.4, compare_numbers="all")
        self.play(chart.reveal())
        for i in range(3):
            chart.focus(i)
            self.wait(1)
        chart.unfocus()
        self.wait()
