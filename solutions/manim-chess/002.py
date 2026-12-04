from manim import *
import manim_chess


class Italian(Scene):
    def construct(self):
        board = manim_chess.Board()
        board.set_board_from_FEN("r1bqkbnr/pppp1ppp/2n5/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R b KQkq - 3 3")
        self.add(board)
        self.wait(2)
