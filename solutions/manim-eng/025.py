from manim import *
from manim_eng import Circuit, Diode, Node, Resistor, VoltageSource


class BridgeRectifier(Scene):
    def construct(self):
        # Ladder form: two diode arms pointing up from the - rail to the + rail,
        # AC source across the arm midpoints, load resistor across the rails.
        d1 = Diode(label="D_1").rotate(PI / 2).shift(LEFT * 1.8 + UP * 1.2)
        d3 = Diode(label="D_3").rotate(PI / 2).shift(LEFT * 1.8 + DOWN * 1.2)
        d2 = Diode(label="D_2").rotate(PI / 2).shift(RIGHT * 1.8 + UP * 1.2)
        d4 = Diode(label="D_4").rotate(PI / 2).shift(RIGHT * 1.8 + DOWN * 1.2)
        mid_l, mid_r = Node().shift(LEFT * 1.8), Node().shift(RIGHT * 1.8)
        plus, minus = Node(label="+").shift(UP * 2.6 + RIGHT * 1.8), Node(label="-").shift(DOWN * 2.6 + RIGHT * 1.8)
        ac = VoltageSource(voltage=r"\sim").shift(ORIGIN)
        load = Resistor(label="R_L").rotate(-PI / 2).shift(RIGHT * 4.5)
        c = Circuit(d1, d2, d3, d4, mid_l, mid_r, plus, minus, ac, load)
        c.connect(mid_l.up, d1.left)        # diode left terminal = anode
        c.connect(d1.right, plus.left)
        c.connect(mid_r.up, d2.left)
        c.connect(d2.right, plus.down)
        c.connect(minus.left, d3.left)
        c.connect(d3.right, mid_l.down)
        c.connect(minus.up, d4.left)
        c.connect(d4.right, mid_r.down)
        c.connect(mid_l.right, ac.left)
        c.connect(ac.right, mid_r.left)
        c.connect(plus.right, load.left)
        c.connect(load.right, minus.right)
        self.play(Create(c), run_time=2)
        self.wait()
