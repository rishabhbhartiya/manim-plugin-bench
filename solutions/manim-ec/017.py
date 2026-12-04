from manim import *
from manim_ec import ADASDiagram, ISLMDiagram


class Linked(Scene):
    def construct(self):
        islm = ISLMDiagram(x_length=4, y_length=3)
        adas = ADASDiagram(x_length=4, y_length=3)
        VGroup(islm, adas).arrange(RIGHT, buff=1.2).shift(DOWN * 0.3)
        titles = VGroup(
            Text("IS-LM", font_size=28).next_to(islm, UP),
            Text("AD-AS", font_size=28).next_to(adas, UP),
        )
        self.play(Create(islm), Create(adas), FadeIn(titles), run_time=2)
        self.play(
            islm.shift_lm(ms=5, show_arrows=True),
            adas.shift_ad(m=30, show_arrows=True),
        )
        self.wait()
