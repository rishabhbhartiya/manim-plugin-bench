from manim import *
from manim_dsa import MGraph


class WeightedGraph(Scene):
    def construct(self):
        graph = {
            "A": [("B", 4), ("C", 2)],
            "B": [("A", 4), ("D", 5)],
            "C": [("A", 2), ("D", 8)],
            "D": [("B", 5), ("C", 8)],
        }
        positions = {"A": LEFT * 3, "B": UP * 2, "C": DOWN * 2, "D": RIGHT * 3}
        g = MGraph(graph, positions)
        self.play(Create(g))
        self.play(g[("A", "C")].animate.highlight())
        self.wait()
