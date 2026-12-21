from manim import DOWN, UP, FadeIn, FadeOut, VGroup

from videos.did_basics.shared.common import BOLD, EFFECT, INK, MUTED, BasicsScene, label


class Title(BasicsScene):
    script = "00_title"
    preview_durations = (3.6,)
    tail = 0.0

    def animate_explanation(self):
        series = label("DID (1)  DID 기초", 30, MUTED)
        title = label("기획전은 예약을 몇 건 늘렸을까?", 58, INK, BOLD)
        brand = label("Causal Studio", 24, MUTED)
        card = VGroup(series, title, brand).arrange(DOWN, buff=0.45)
        with self.clock.beat():
            self.play(FadeIn(series, shift=UP * 0.1), FadeIn(title, shift=UP * 0.15), run_time=0.9)
            self.play(FadeIn(brand), run_time=0.5)
            self.wait(1.5)
            self.play(FadeOut(card), run_time=0.6)
