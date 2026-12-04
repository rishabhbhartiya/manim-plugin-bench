from manim import *
from manim_ml.neural_network import *


def play_forward(scene, nn, **kwargs):
    # NeuralNetwork.make_forward_pass_animation() crashes on manim 0.22,
    # so play each layer's own forward pass and skip the empty ones.
    for layer in nn.all_layers:
        anim = layer.make_forward_pass_animation()
        if not isinstance(anim, AnimationGroup) or anim.animations:
            scene.play(anim, **kwargs)


class Compare(Scene):
    def construct(self):
        small = NeuralNetwork([FeedForwardLayer(2), FeedForwardLayer(3), FeedForwardLayer(2)], title="Small")
        large = NeuralNetwork(
            [FeedForwardLayer(4), FeedForwardLayer(6), FeedForwardLayer(6), FeedForwardLayer(3)],
            title="Large",
        )
        small.scale(1.5)  # NeuralNetwork.scale() returns None, so no chaining
        small.shift(LEFT * 3.5)
        large.scale(1.5)
        large.shift(RIGHT * 2.5)
        self.play(Create(small), Create(large))
        play_forward(self, small)
        play_forward(self, large)
        self.wait()
