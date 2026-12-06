from manim import FadeTransform, DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, Rectangle, ReplacementTransform, Transform, ValueTracker, VGroup, always_redraw

from videos.did_basics.shared.common import (
    AFTER_X, BOLD, CONTROL, EFFECT, INK, MEASURE_X, MUTED, BasicsScene, at, estimate, label, measure, rides, top_text, vy,
)
from videos.did_basics.shared.data import TREAT_AFTER, TREAT_BEFORE

WOBBLE_END = 10_600


def split_bar(boundary):
    """+2,000 막대를 연말 몫(파랑, 아래)과 기획전 몫(노랑, 위)으로 나눈다."""
    x, w = MEASURE_X + 0.1, 0.42
    low = Rectangle(width=w, height=vy(boundary) - vy(TREAT_BEFORE)).set_stroke(width=0).set_fill(CONTROL, 0.85)
    low.move_to(at(x, (vy(boundary) + vy(TREAT_BEFORE)) / 2))
    high = Rectangle(width=w, height=vy(TREAT_AFTER) - vy(boundary)).set_stroke(width=0).set_fill(EFFECT, 0.85)
    high.move_to(at(x, (vy(TREAT_AFTER) + vy(boundary)) / 2))
    tags = VGroup(
        label("기획전 몫 ?", 24, EFFECT).next_to(high, RIGHT, buff=0.2),
        label("연말 몫 ?", 24, CONTROL).next_to(low, RIGHT, buff=0.2),
    )
    return VGroup(low, high, tags)


class BeforeAfter(BasicsScene):
    script = "03_before_after"
    preview_durations = (13.1, 11.5, 10.7, 13.3)

    def animate_explanation(self):
        c = self.chart
        hero = label("보이지 않는 점선", 28, INK, BOLD).move_to(at(-0.6, -1.0))
        level = ValueTracker(WOBBLE_END)
        line = always_redraw(lambda: VGroup(*estimate(level.get_value(), text=label("?", 40, INK, BOLD))))
        self.add(c.frame, c.treated, line, hero)

        title = top_text("전후 비교: 예약이 그대로였다면?", 34)
        with self.clock.beat():
            self.play(FadeIn(title, shift=DOWN * 0.1), FadeOut(hero), run_time=0.8)
            self.play(level.animate.set_value(TREAT_BEFORE), run_time=1.6)
            flat = VGroup(*estimate(TREAT_BEFORE))
            self.remove(line)
            self.add(flat)

        effect = measure(TREAT_BEFORE, TREAT_AFTER, EFFECT, note="효과?")
        with self.clock.beat():
            self.play(FadeIn(effect), run_time=1.0)

        season = Arrow(at(AFTER_X - 0.9, -1.75), at(AFTER_X - 0.9, -0.45), color=CONTROL, stroke_width=10,
                       max_tip_length_to_length_ratio=0.25).set_opacity(0.55)
        season_tag = label("연말에는 원래 예약이 늘어난다", 26, CONTROL).next_to(season, LEFT, buff=0.25)
        with self.clock.beat():
            self.play(FadeTransform(title, (title := top_text("연말에는 기획전이 없어도 늘지 않을까?", 34))), run_time=0.8)
            self.play(FadeIn(season, shift=UP * 0.3), FadeIn(season_tag), run_time=1.0)

        boundary = ValueTracker(11_000)
        bar = always_redraw(lambda: split_bar(boundary.get_value()))
        with self.clock.beat():
            self.play(FadeOut(effect[1][1:]), FadeIn(bar), run_time=1.0)
            for target in (10_500, 11_500, 10_800, 11_200):
                self.play(boundary.animate.set_value(target), run_time=1.3)
            self.play(FadeTransform(title, (title := top_text("두 몫을 어떻게 나눌까?", 34))), run_time=0.8)
