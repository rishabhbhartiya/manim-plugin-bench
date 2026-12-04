from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.services.gtts import GTTSService


class SmokeVoiceover(VoiceoverScene):
    def construct(self):
        self.set_speech_service(GTTSService())
        circle = Circle()
        with self.voiceover(text="This circle is drawn while I speak.") as tracker:
            self.play(Create(circle), run_time=tracker.duration)
