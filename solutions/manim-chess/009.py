from manim import *
import manim_chess


class Ruy(Scene):
    def construct(self):
        board = manim_chess.Board()
        board.set_board_from_FEN("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
        moves = manim_chess.convert_from_PGN("""[Event "Ruy Lopez"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6""")
        self.add(board)
        manim_chess.play_game(scene=self, board=board, moves=moves)
        self.wait()
