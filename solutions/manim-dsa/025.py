import heapq

from manim import *
from manim_dsa import MArray, MGraph


class Dijkstra(Scene):
    def construct(self):
        graph = {
            "A": [("B", 4), ("C", 1)],
            "B": [("A", 4), ("C", 2), ("D", 5)],
            "C": [("A", 1), ("B", 2), ("D", 8)],
            "D": [("B", 5), ("C", 8)],
        }
        pos = {"A": LEFT * 3, "B": UP * 1.5, "C": DOWN * 1.5, "D": RIGHT * 3}
        g = MGraph(graph, pos).scale(0.8).shift(UP * 0.6)
        names = list(graph)
        dist = {n: float("inf") for n in names}
        dist["A"] = 0
        table = MArray(["0", "-", "-", "-"]).scale(0.7).to_edge(DOWN, buff=0.7)  # "-" = not reached yet
        labels = VGroup(*[Text(n, font_size=24).next_to(table.elements[i], DOWN, buff=0.15)
                          for i, n in enumerate(names)])
        self.play(Create(g), Create(table), Write(labels))

        pq, done, parent = [(0, "A")], set(), {}
        while pq:
            d, u = heapq.heappop(pq)
            if u in done:
                continue
            done.add(u)
            anims = [g[u].animate.highlight(GREEN)]
            if u in parent:
                anims.append(g[(parent[u], u)].animate.highlight(GREEN))
            self.play(*anims)
            for v, w in graph[u]:
                if v not in done and d + w < dist[v]:
                    dist[v] = d + w
                    parent[v] = u
                    heapq.heappush(pq, (dist[v], v))
                    self.play(table.elements[names.index(v)].animate.set_value(dist[v]))
        self.wait()
