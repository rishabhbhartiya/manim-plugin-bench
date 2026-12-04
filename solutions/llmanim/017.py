from manim import *
from llmanim.blocks.transformer_block import TransformerBlockDiagram


class EncDec(Scene):
    def construct(self):
        enc = TransformerBlockDiagram(style="encoder")
        dec = TransformerBlockDiagram(style="decoder")
        pair = VGroup(enc, dec).arrange(RIGHT, buff=1.5)
        pair.scale_to_fit_height(min(pair.height, config.frame_height - 1.6)).shift(DOWN * 0.3)
        titles = VGroup(
            Text("Encoder", font_size=30).next_to(enc, UP),
            Text("Decoder", font_size=30).next_to(dec, UP),
        )
        self.play(enc.appear_animation(), dec.appear_animation(), FadeIn(titles))
        self.play(enc.flow_animation(), dec.flow_animation())
        self.play(enc.highlight_sublayer("FFN"), dec.highlight_sublayer("FFN"))
        self.wait()
