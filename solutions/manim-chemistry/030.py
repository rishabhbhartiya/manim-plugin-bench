from manim import *
from manim_chemistry import BohrAtom


class ShellFilling(Scene):
    def construct(self):
        symbols = ["H", "He", "Li", "Be", "B", "C", "N", "O", "F", "Ne"]
        neutrons = [0, 2, 4, 5, 6, 6, 7, 8, 10, 10]
        atom, label = None, None
        for z, (sym, n) in enumerate(zip(symbols, neutrons), start=1):
            new_atom = BohrAtom(e=z, p=z, n=n).scale(0.9).shift(LEFT * 1.5)
            new_label = VGroup(Text(sym, font_size=72), Text(f"Z = {z}", font_size=32)).arrange(DOWN)
            new_label.shift(RIGHT * 4)
            if atom is None:
                self.play(Create(new_atom), Write(new_label))
            else:
                self.play(ReplacementTransform(atom, new_atom), ReplacementTransform(label, new_label),
                          run_time=0.8)
            atom, label = new_atom, new_label
        self.play(Circumscribe(atom))
        self.wait()
