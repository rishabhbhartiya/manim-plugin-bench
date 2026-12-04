from manim import *
from manim_code_blocks import CodeBlock, Python, Theme


DRACULA = Theme(
    colors={
        "#FF79C6": ["keyword"],
        "#50FA7B": ["function"],
        "#F1FA8C": ["string"],
        "#BD93F9": ["number"],
        "#6272A4": ["comment"],
    },
    group_matchers=["#FFB86C", "#8BE9FD"],
)


class Themed(Scene):
    def construct(self):
        src = 'def label(n):\n    # describe n\n    return "n=" + str(n * 2)'
        code = CodeBlock(src, language=Python, theme=DRACULA).scale(2)
        self.play(*code.create())
        self.wait()
