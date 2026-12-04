from manim import *
from manim_eng import Circuit, Node, OpenNode, Resistor, VoltageSource


class TheveninEquivalent(Scene):
    def construct(self):
        source = VoltageSource(voltage=r"12\,\mathrm{V}").rotate(PI / 2).move_to(LEFT * 4)
        r1 = Resistor(label="R_1", annotation=r"4\,\Omega").move_to(LEFT * 2 + UP * 1.5)
        r2 = Resistor(label="R_2", annotation=r"4\,\Omega").rotate(-PI / 2).move_to(ORIGIN)
        top, bot = Node().move_to(UP * 1.5), Node().move_to(DOWN * 1.5)
        a, b = OpenNode(label="a").move_to(RIGHT * 2 + UP * 1.5), OpenNode(label="b").move_to(RIGHT * 2 + DOWN * 1.5)
        original = Circuit(source, r1, r2, top, bot, a, b)
        original.connect(source.right, r1.left)
        original.connect(r1.right, top.left)
        original.connect(top.down, r2.left)
        original.connect(r2.right, bot.up)
        original.connect(top.right, a.left)
        original.connect(bot.right, b.left)
        original.connect(bot.left, source.left)
        self.play(Create(original), run_time=2)
        work = MathTex(r"V_{th} = 12\cdot\frac{4}{4+4} = 6\,\mathrm{V}", r"\quad R_{th} = 4 \parallel 4 = 2\,\Omega")
        work.scale(0.8).to_edge(DOWN)
        self.play(Write(work))

        vth = VoltageSource(voltage=r"6\,\mathrm{V}", label="V_{th}").rotate(PI / 2).move_to(LEFT * 2)
        rth = Resistor(label="R_{th}", annotation=r"2\,\Omega").move_to(UP * 1.5)
        a2, b2 = OpenNode(label="a").move_to(RIGHT * 2 + UP * 1.5), OpenNode(label="b").move_to(RIGHT * 2 + DOWN * 1.5)
        equivalent = Circuit(vth, rth, a2, b2)
        equivalent.connect(vth.right, rth.left)
        equivalent.connect(rth.right, a2.left)
        equivalent.connect(vth.left, b2.left)
        self.play(FadeOut(original), run_time=0.8)
        self.play(Create(equivalent), run_time=1.5)
        self.play(Write(Text("Thevenin equivalent", font_size=32).to_edge(UP)))
        self.wait()
