from manim import *
from manim_eng import LED, Battery, Circuit, Resistor, Switch


class LEDCircuit(Scene):
    def construct(self):
        battery = Battery(voltage=r"5\,\mathrm{V}").rotate(PI / 2).shift(LEFT * 3.5)
        resistor = Resistor(label="R", annotation=r"330\,\Omega").shift(UP * 2 + LEFT * 0.5)
        led = LED(label="D_1").rotate(-PI / 2).shift(RIGHT * 3)
        switch = Switch(label="S").shift(DOWN * 2)
        circuit = Circuit(battery, resistor, led, switch)
        circuit.connect(battery.right, resistor.left)
        circuit.connect(resistor.right, led.left)   # anode on top, current flows down
        circuit.connect(led.right, switch.right)
        circuit.connect(switch.left, battery.left)
        self.play(Create(circuit))
        self.play(switch.animate.close())
        glow = Circle(radius=0.6, color=YELLOW, fill_opacity=0.3, stroke_width=0).move_to(led.get_center())
        self.play(FadeIn(glow))
        self.wait()
