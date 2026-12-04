from manim import *
from manim_chemistry import BohrAtom, NamedFormula


class ElectronTransfer(Scene):
    def construct(self):
        na = BohrAtom(e=11, p=11, n=12).scale(0.55).shift(LEFT * 3.3)
        cl = BohrAtom(e=17, p=17, n=18, electron_color=GREEN).scale(0.55).shift(RIGHT * 3.3)
        na_label = Text("Na", font_size=36).next_to(na, DOWN)
        cl_label = Text("Cl", font_size=36).next_to(cl, DOWN)
        self.play(Create(na), Create(cl), Write(na_label), Write(cl_label))

        electron = na.get_electrons()[-1][0]  # sodium's single valence electron
        cl_outer = cl.get_orbitals()[-1]
        # The free spot in chlorine's outer shell (7 electrons, so one gap between dots).
        target = cl_outer.point_at_angle(TAU / 14)
        self.play(Indicate(electron, scale_factor=2.5))
        self.play(MoveAlongPath(electron, ArcBetweenPoints(electron.get_center(), target, angle=-PI / 3)),
                  run_time=2)
        self.play(FadeOut(na.get_orbitals()[-1]))
        self.play(
            Transform(na_label, MarkupText("Na<sup>+</sup>", font_size=36).move_to(na_label)),
            Transform(cl_label, MarkupText("Cl<sup>-</sup>", font_size=36).move_to(cl_label)),
        )
        salt = NamedFormula("Sodium", "Chloride", "NaCl", metal_color=ORANGE, non_metal_color=GREEN).to_edge(UP)
        self.play(Write(salt))
        self.wait()
