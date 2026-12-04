from manim import *
from manim_ml.neural_network import *
import numpy as np


IMG = (np.indices((28, 28)).sum(axis=0) % 8 * 32).astype(np.uint8)


class ImageNet(Scene):
    def construct(self):
        nn = NeuralNetwork([ImageLayer(IMG, height=1.5), FeedForwardLayer(3), FeedForwardLayer(3)])
        nn.scale(2)
        self.play(FadeIn(nn))
        self.wait()
