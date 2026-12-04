import os
import tempfile

from manim import *
from manim_chemistry import ChemicalFormula, MMoleculeObject


def write_mol(atoms, bonds):
    """Write a V2000 MOL file. atoms: [(symbol, x, y)], bonds: [(i, j, order)], 1-based."""
    lines = ["molecule", "  manim", ""]
    lines.append(f"{len(atoms):3d}{len(bonds):3d}  0  0  0  0  0  0  0  0999 V2000")
    for s, x, y in atoms:
        lines.append(f"{x:10.4f}{y:10.4f}{0:10.4f} {s:<3} 0  0  0  0  0  0  0  0  0  0  0  0")
    for i, j, order in bonds:
        lines.append(f"{i:3d}{j:3d}{order:3d}  0")
    lines.append("M  END")
    fd, path = tempfile.mkstemp(suffix=".mol")
    with os.fdopen(fd, "w") as f:
        f.write("\n".join(lines) + "\n")
    return path  # molecule_from_string(format="mol") is broken in 0.5.1, so go through a file


class FormulaToStructure(Scene):
    def construct(self):
        formula = ChemicalFormula("C2H6O").scale(2)
        self.play(Write(formula))
        ethanol = MMoleculeObject.molecule_from_file(
            write_mol([("C", 0, 0), ("C", 1.3, 0.75), ("O", 2.6, 0)], [(1, 2, 1), (2, 3, 1)])
        ).scale(1.5)
        self.play(ReplacementTransform(formula, ethanol))
        self.play(Write(Text("Ethanol").next_to(ethanol, DOWN, buff=0.8)))
        self.wait()
