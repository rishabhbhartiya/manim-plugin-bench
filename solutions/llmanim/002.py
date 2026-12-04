from manim import *
from llmanim.base.shapes import MatrixBox


class Matrix(Scene):
    def construct(self):
        mat = MatrixBox(rows=4, cols=6)
        self.play(mat.fill_anim())
        self.play(mat.highlight_row(2))
        self.wait()
