from manim import *
from manim_eng import Battery, Circuit, Resistor, Switch


class SwitchedLoop(Scene):
    def construct(self):
        battery = Battery(voltage=r"12\,\mathrm{V}").rotate(PI / 2).shift(LEFT * 3)
        switch = Switch(label="S").shift(UP * 2)
        resistor = Resistor(label="R").rotate(-PI / 2).shift(RIGHT * 3)
        circuit = Circuit(battery, switch, resistor)
        circuit.connect(battery.right, switch.left)
        circuit.connect(switch.right, resistor.left)
        circuit.connect(resistor.right, battery.left)
        self.play(Create(circuit))
        self.play(switch.animate.close())
        self.play(resistor.animate.set_current("I", "left"))
        self.wait()
