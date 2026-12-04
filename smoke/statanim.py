from manim import *
from statanim.props.card import CardFacing, Deck3D, standard_deck


class SmokeStatanim(Scene):
    def construct(self):
        deck = Deck3D(cards=standard_deck(shuffle=True, seed=0), initial_facing=CardFacing.FACE_DOWN)
        self.play(FadeIn(deck))
        self.wait(0.5)
