from manim import *
from llmanim.tokenization.token_box import TokenRow


class SmokeLLManim(Scene):
    def construct(self):
        row = TokenRow(tokens=["The", " cat", " sat"], ids=[464, 3797, 3332])
        self.play(FadeIn(row))
        self.wait(0.5)
