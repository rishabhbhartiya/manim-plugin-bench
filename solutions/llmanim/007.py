from manim import *
from llmanim.embeddings.positional_encoding import PEMatrix


class PE(Scene):
    def construct(self):
        pe = PEMatrix(seq_len=16, d_model=24)
        pe.scale_to_fit_width(min(pe.width, config.frame_width - 1)).move_to(ORIGIN)
        self.play(pe.appear_animation())
        self.play(pe.highlight_row(5))
        self.wait()
