from manim import *
from manim_hardware import ArithmeticLogicUnit


class AllOps(Scene):
    def construct(self):
        alu = ArithmeticLogicUnit()
        self.add(alu)
        for op in ["ADD", "SUB", "AND", "OR", "XOR"]:
            self.play(alu.execute_op(op, 12, 10))
        self.wait()
