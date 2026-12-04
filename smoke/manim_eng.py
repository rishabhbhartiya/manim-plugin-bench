from manim import *
from manim_eng import Battery, Resistor


class SmokeEng(Scene):
    def construct(self):
        battery = Battery(voltage="9 V").shift(LEFT * 2)
        resistor = Resistor().shift(RIGHT * 2)
        self.play(Create(battery), Create(resistor))
        self.wait(0.5)
