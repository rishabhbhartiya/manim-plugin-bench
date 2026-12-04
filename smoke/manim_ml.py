from manim import *
from manim_ml.neural_network import FeedForwardLayer, NeuralNetwork


class SmokeML(Scene):
    def construct(self):
        # make_forward_pass_animation() fails on Manim 0.22.1 (it builds an
        # AnimationGroup with no animations), so the smoke test only draws.
        nn = NeuralNetwork([FeedForwardLayer(3), FeedForwardLayer(5), FeedForwardLayer(2)])
        self.play(Create(nn))
        self.wait(0.5)
