from manim import *
import manim_chess


class Fork(Scene):
    def construct(self):
        board = manim_chess.Board()
        board.set_board_from_FEN("r3k3/8/8/3N4/8/8/8/4K3 w - - 0 1")
        self.add(board)
        self.wait()
        board.move_piece("d5", "c7")
        self.wait()
        board.draw_arrow("c7", "e8")
        board.draw_arrow("c7", "a8")
        board.mark_square("e8")
        board.mark_square("a8")
        self.wait(2)
