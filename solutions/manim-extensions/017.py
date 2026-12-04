from manim import *
from manim_extensions.economics import SupplyDemandDiagram


class Market(Scene):
    def construct(self):
        diagram = SupplyDemandDiagram(
            demand_func=lambda q: 9 - 0.5 * q,
            supply_func=lambda q: 1 + 0.5 * q,
            show_equilibrium=True,
        )
        self.play(Create(diagram))
        self.play(diagram.get_shift_animation("supply", lambda q: 3 + 0.5 * q, show_arrows=True))
        self.wait()
