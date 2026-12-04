from manim import *
from manim_hardware import HardwareDatapath


class AndCycle(Scene):
    def construct(self):
        hw = HardwareDatapath(8, 4)
        self.add(hw)
        self.play(hw.registers.write_register(1, 12))
        self.play(hw.registers.write_register(2, 10))
        self.play(hw.clock_cycle("AND", destination=5))
        self.wait()
