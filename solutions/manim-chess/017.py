from manim import *
import manim_chess

FEN = "6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1"


class BackRank(Scene):
    def construct(self):
        board = manim_chess.Board()
        board.set_board_from_FEN(FEN)
        self.add(board)
        self.wait()
        board.draw_arrow("a1", "a8")
        self.wait()
        board.remove_arrows()
        moves = manim_chess.convert_from_PGN("""[Event "Puzzle"]

1. Ra8#""", FEN=FEN)
        manim_chess.play_game(scene=self, board=board, moves=moves)
        board.mark_square("g8")
        self.wait()
