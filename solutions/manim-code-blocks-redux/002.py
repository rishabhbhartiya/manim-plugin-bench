from manim import *
from manim_code_blocks import CodeBlock, Rust


class HelloRust(Scene):
    def construct(self):
        src = 'fn main() {\n    println!("Hello, world!");\n}'
        code = CodeBlock(src, language=Rust).scale(2)
        self.play(*code.create(run_time=2))
        self.wait()
