from manim import *
import manim_chess


class Build(Scene):
    def construct(self):
        board = manim_chess.Board()
        self.add(board)
        self.wait(0.5)
        board.add_piece("K", True, "e1")
        self.wait(0.5)
        board.add_piece("Q", True, "d1")
        self.wait(0.5)
        board.add_piece("K", False, "e8")
        self.wait()
