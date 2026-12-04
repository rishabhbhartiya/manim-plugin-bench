from manim import *
from manim_ml.neural_network import *


class Pulse(Scene):
    def construct(self):
        hidden = FeedForwardLayer(5)
        nn = NeuralNetwork([FeedForwardLayer(3), hidden, FeedForwardLayer(3)])
        nn.scale(2)
        self.add(nn)
        for _ in range(2):
            self.play(hidden.make_forward_pass_animation())
        self.wait()
