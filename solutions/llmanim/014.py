from manim import *
from llmanim.tokenization.token_box import RawTextDisplay, TokenRow


class RawText(Scene):
    def construct(self):
        text = RawTextDisplay("Attention is all you need")
        self.play(text.reveal_words())
        self.play(text.highlight_word(0))
        self.play(text.fade_to_tokens())
        row = TokenRow(["Attention", "is", "all", "you", "need"], token_ids=[0, 1, 2, 3, 4])
        self.play(row.appear())
        self.wait()
