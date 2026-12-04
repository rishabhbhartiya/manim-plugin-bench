from manim import *
from manim_dsa import MStack


class StackPush(Scene):
    def construct(self):
        stack = MStack([10, 20, 30])
        self.play(Create(stack))
        self.play(stack.animate.append(40))
        self.wait()
