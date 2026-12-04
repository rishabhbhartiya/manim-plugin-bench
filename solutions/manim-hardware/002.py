from manim import *
from manim_hardware import RegisterFile


class Write(Scene):
    def construct(self):
        regs = RegisterFile(4, 8)
        self.add(regs)
        self.play(regs.write_register(1, 5))
        self.wait()
