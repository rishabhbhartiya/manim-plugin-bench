from manim import *
from manim_code_blocks import CodeBlock, Go


class GoTitle(Scene):
    def construct(self):
        src = "func add(a int, b int) int {\n    return a + b\n}"
        code = CodeBlock(src, language=Go).scale(2)
        self.play(*code.create())
        self.play(Create(SurroundingRectangle(code.title, color=YELLOW, buff=0.08)))
        self.wait()
