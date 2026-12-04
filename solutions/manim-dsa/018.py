from manim import *
from manim_dsa import MArray, MVariable


class LinearSearch(Scene):
    def construct(self):
        values = [8, 3, 6, 1, 9, 4]
        target = 9
        arr = MArray(values).add_indexes()
        i_var = MVariable(0).add_label(Text("i")).next_to(arr, DOWN, buff=1)
        self.play(Create(arr), Create(i_var))
        for i, v in enumerate(values):
            self.play(i_var.animate.set_value(i), arr.elements[i].animate.highlight())
            if v == target:
                self.play(arr.elements[i].animate.highlight(GREEN))
                break
            self.play(arr.elements[i].animate.unhighlight())
        self.wait()
