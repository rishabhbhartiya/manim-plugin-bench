from manim import *
from manim_code_blocks import CodeBlock, TypeScript


class Iface(Scene):
    def construct(self):
        code = CodeBlock("interface User {\n    name: string;\n    age: number;\n}", language=TypeScript).scale(2)
        self.play(*code.create())
        self.play(Indicate(code.code))
        self.wait()
