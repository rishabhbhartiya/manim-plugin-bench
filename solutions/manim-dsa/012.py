from manim import *
from manim_dsa import MStack, MStackStyle


class CallStack(Scene):
    def construct(self):
        stack = (
            MStack(["f", "g", "h"], style=MStackStyle.GREEN)
            .add_label(Text("Call Stack"))
            .scale(0.8)
            .move_to(ORIGIN)
        )
        self.play(Create(stack))
        self.wait()
