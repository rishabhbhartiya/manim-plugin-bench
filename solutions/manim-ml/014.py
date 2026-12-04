from manim import *
from manim_ml.neural_network import *


def play_forward(scene, nn, **kwargs):
    # NeuralNetwork.make_forward_pass_animation() crashes on manim 0.22,
    # so play each layer's own forward pass and skip the empty ones.
    for layer in nn.all_layers:
        anim = layer.make_forward_pass_animation()
        if not isinstance(anim, AnimationGroup) or anim.animations:
            scene.play(anim, **kwargs)


class Embedding(Scene):
    def construct(self):
        nn = NeuralNetwork([
            FeedForwardLayer(5),
            FeedForwardLayer(3),
            EmbeddingLayer(dist_theme="ellipse").scale(2),
            FeedForwardLayer(3),
            FeedForwardLayer(5),
        ])
        nn.scale(1.5)
        self.play(FadeIn(nn))
        play_forward(self, nn)
