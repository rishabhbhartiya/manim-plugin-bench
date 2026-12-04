from collections import deque

from manim import *
from manim_dsa import MArray, MGraph


class TopologicalSort(Scene):
    def construct(self):
        dag = {"A": ["C"], "B": ["C", "D"], "C": ["E"], "D": ["E"], "E": ["F"], "F": []}
        pos = {"A": LEFT * 4 + UP, "B": LEFT * 4 + DOWN, "C": LEFT * 1.5 + UP,
               "D": LEFT * 1.5 + DOWN, "E": RIGHT * 1.5, "F": RIGHT * 4}
        g = MGraph(dag, pos).scale(0.8).shift(UP * 0.7)
        order = MArray([]).scale(0.7).move_to(LEFT * 2 + DOWN * 2.8)
        self.play(Create(g), Create(order))

        indeg = {n: 0 for n in dag}
        for u in dag:
            for v in dag[u]:
                indeg[v] += 1
        queue = deque(n for n in dag if indeg[n] == 0)
        while queue:
            u = queue.popleft()
            self.play(g[u].animate.highlight(GREEN))
            self.play(order.animate.append(u))
            for v in dag[u]:
                self.play(g[(u, v)].animate.highlight(GREEN))
                indeg[v] -= 1
                if indeg[v] == 0:
                    queue.append(v)
        self.wait()
