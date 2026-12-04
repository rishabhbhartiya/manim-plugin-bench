from manim import *
from manim_ml.neural_network import *


class Titled(Scene):
    def construct(self):
        nn = NeuralNetwork(
            [FeedForwardLayer(4), FeedForwardLayer(6), FeedForwardLayer(6), FeedForwardLayer(2)],
            title="Classifier",
        )
        nn.scale(1.8)
        self.play(Create(nn))
        self.wait()
