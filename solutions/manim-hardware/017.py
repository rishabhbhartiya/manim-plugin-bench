from manim import *
from manim_hardware import HardwareDatapath


class Logic(Scene):
    def construct(self):
        hw = HardwareDatapath(4, 8).scale(0.7).shift(DOWN * 0.4)
        title = Text("AND then OR", font_size=36).to_edge(UP)
        self.add(hw, title)
        self.play(hw.registers.write_register(1, 204))
        self.play(hw.registers.write_register(2, 170))
        self.play(hw.clock_cycle("AND"))
        self.play(hw.clock_cycle("OR", source_a=3, source_b=1, destination=0))
        self.wait()
