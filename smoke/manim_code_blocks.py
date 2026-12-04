from manim import *
from manim_code_blocks import CodeBlock, Python


class SmokeCodeBlocks(Scene):
    def construct(self):
        code = CodeBlock(
            """
            def add(a, b):
                return a + b
            """,
            language=Python,
        )
        self.play(*code.create(run_time=1.5))
        self.wait(0.5)
