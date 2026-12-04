from manim import *
from llmanim.tokenization.token_box import TokenSplitAnimation


class Split(Scene):
    def construct(self):
        split = TokenSplitAnimation("unbelievable", ["un", "believ", "able"])
        split.play_full(self)
        self.wait()
