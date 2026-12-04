from manim import *
from manim_code_blocks import CodeBlock, JavaScript, Python


class Translate(Scene):
    def construct(self):
        py = CodeBlock("squares = [x * x for x in range(5)]", language=Python)
        js = CodeBlock("const squares = [0, 1, 2, 3, 4].map(function (x) { return x * x; });", language=JavaScript)
        for b in (py, js):
            b.scale_to_fit_width(min(b.width * 2, config.frame_width - 1.5))
        py.to_edge(UP, buff=1)
        js.to_edge(DOWN, buff=1)
        arrow = Arrow(py.get_bottom(), js.get_top(), buff=0.3)
        self.play(*py.create())
        self.play(GrowArrow(arrow))
        self.play(*js.create())
        self.wait()
