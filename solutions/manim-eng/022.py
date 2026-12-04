from manim import *
from manim_eng import Circuit, Resistor, VoltageSource


class OhmsLaw(Scene):
    def construct(self):
        source = VoltageSource(voltage=r"10\,\mathrm{V}").rotate(PI / 2).shift(LEFT * 3)
        resistor = Resistor(label="R", annotation=r"5\,\Omega").rotate(-PI / 2).shift(RIGHT * 1)
        circuit = Circuit(source, resistor)
        circuit.connect(source.right, resistor.left)
        circuit.connect(resistor.right, source.left)
        self.play(Create(circuit))
        self.play(resistor.animate.set_current("I", "left"))
        steps = VGroup(MathTex(r"I = \frac{V}{R}"), MathTex(r"I = \frac{10}{5}"), MathTex(r"I = 2\,\mathrm{A}"))
        steps.arrange(DOWN, aligned_edge=LEFT).to_edge(RIGHT, buff=0.8)
        for s in steps:
            self.play(Write(s))
        self.play(resistor.animate.set_current(r"2\,\mathrm{A}", "left"))
        self.wait()
