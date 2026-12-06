from manim import FadeTransform, DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, Transform, ValueTracker, VGroup, always_redraw, linear

from videos.did_basics.shared.common import (
    at, AFTER_X, BOLD, EFFECT, INK, MUTED, BasicsScene, estimate, goal_card, label, top_text,
)
from videos.did_basics.shared.data import TREAT_BEFORE

WOBBLE_END = 10_600


class WhatWeWant(BasicsScene):
    script = "02_what_we_want"
    preview_durations = (8.1, 16.6, 10.6, 13.3)

    def animate_explanation(self):
        c = self.chart
        goal = goal_card()
        mark = label("?", 64, EFFECT, BOLD).next_to(c.treat_growth[1], UP, buff=0.25)
        self.add(c.frame, c.treated, c.treat_growth, mark, goal)
        question = top_text("무엇과 비교해야 할까?", 36)

        with self.clock.beat():
            self.play(FadeOut(goal), FadeOut(c.treat_growth), FadeOut(mark), run_time=0.8)
            self.play(FadeIn(question, shift=DOWN * 0.1), run_time=0.7)

        unknown = label("?", 40, INK, BOLD)
        path, point = estimate(11_000, text=unknown)
        actual_tag = label("참여한 세계 (실제)", 24, INK).next_to(c.treated_to, UP, buff=0.25)
        other_tag = label("참여하지 않은 세계", 24, MUTED).next_to(point, DOWN, buff=0.3).shift(RIGHT * 0.2)
        formula = top_text("효과  =  실제 예약  −  참여하지 않았더라면 발생했을 예약", 30)
        with self.clock.beat():
            self.play(FadeIn(actual_tag), run_time=0.6)
            self.play(Create(path), FadeIn(point), FadeIn(other_tag), run_time=1.6)
            self.wait(4.0)
            self.play(FadeTransform(question, formula), run_time=1.0)

        hidden = label("볼 수 없다", 30, MUTED, BOLD).next_to(point, RIGHT, buff=0.6)
        with self.clock.beat():
            self.play(path.animate.set_opacity(0.18), point.animate.set_opacity(0.25), FadeIn(hidden), run_time=1.0)

        level = ValueTracker(11_000)
        wobble = always_redraw(lambda: VGroup(*estimate(level.get_value(), text=label("?", 40, INK, BOLD))))
        hero = label("보이지 않는 점선", 28, INK, BOLD).move_to(at(-0.6, -1.0))
        with self.clock.beat():
            self.remove(path, point)
            self.add(wobble)
            self.play(FadeOut(hidden), FadeOut(other_tag), FadeOut(actual_tag), FadeOut(formula), FadeIn(hero), run_time=0.8)
            for target in (10_200, 11_700, 10_400, WOBBLE_END):
                self.play(level.animate.set_value(target), run_time=1.6)
