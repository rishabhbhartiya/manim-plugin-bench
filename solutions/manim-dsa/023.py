from manim import *
from manim_dsa import MArray, MStack


class BalancedParens(Scene):
    def construct(self):
        s = "(()())"
        chars = MArray(list(s)).add_indexes().move_to(LEFT * 2.5)
        stack = MStack().scale(0.6).move_to(RIGHT * 3.5)
        self.play(Create(chars), Create(stack))
        depth = 0
        for i, ch in enumerate(s):
            self.play(chars.elements[i].animate.highlight())
            if ch == "(":
                self.play(stack.animate.append("("))
                depth += 1
            else:
                self.play(stack.animate.pop())
                depth -= 1
            self.play(chars.elements[i].animate.unhighlight())
        verdict = Text("balanced" if depth == 0 else "not balanced", color=GREEN)
        self.play(Write(verdict.next_to(chars, DOWN, buff=1)))
        self.wait()
