from manim import FadeTransform, DOWN, LEFT, RIGHT, UP, Arrow, Create, DoubleArrow, FadeIn, FadeOut, Flash, Line, Transform, ValueTracker, VGroup, always_redraw

from videos.did_basics.shared.common import (
    AFTER_X, BEFORE_X, BOLD, CONTROL, EFFECT, INK, MEASURE_X, MUTED, BasicsScene, at, estimate, label, measure, rides, top_text, vy,
)
from videos.did_basics.shared.data import CONTROL_AFTER, CONTROL_BEFORE, TREAT_AFTER, TREAT_BEFORE
from videos.did_basics.ko.scenes.scene_03_before_after import split_bar


class Control(BasicsScene):
    script = "04_control"
    preview_durations = (11.9, 13.3, 10.8, 15.2)

    def animate_explanation(self):
        c = self.chart
        flat = VGroup(*estimate(TREAT_BEFORE))
        effect = measure(TREAT_BEFORE, TREAT_AFTER, EFFECT, note="효과?")
        bar = split_bar(11_200)
        season = Arrow(at(AFTER_X - 0.9, -1.75), at(AFTER_X - 0.9, -0.45), color=CONTROL, stroke_width=10,
                       max_tip_length_to_length_ratio=0.25).set_opacity(0.55)
        season_tag = label("연말에는 원래 예약이 늘어난다", 26, CONTROL).next_to(season, LEFT, buff=0.25)
        title = top_text("두 몫을 어떻게 나눌까?", 34)
        self.add(c.frame, c.treated, flat, effect[0], effect[1][0], bar, season, season_tag, title)

        with self.clock.beat():
            self.play(FadeOut(VGroup(flat, effect[0], effect[1][0], bar, season, season_tag)),
                      FadeTransform(title, (title := top_text("같은 연말, 기획전에 참여하지 않은 매장", 34))), run_time=1.0)
            self.wait(1.5)
            self.play(FadeIn(c.control_from, scale=0.8), FadeIn(c.control_name), run_time=0.9)

        with self.clock.beat():
            self.play(FadeIn(c.control_to, scale=0.8), run_time=0.7)
            self.play(Create(c.control_line), run_time=1.0)
            self.wait(2.5)
            growth = measure(CONTROL_BEFORE, CONTROL_AFTER, CONTROL, note="연말 흐름")
            self.play(FadeIn(growth), run_time=1.0)

        ticks = VGroup(*[
            Line(at(MEASURE_X - 0.07, vy(v)), at(MEASURE_X + 0.07, vy(v)), color=CONTROL, stroke_width=2.6)
            for v in (8_250, 8_500, 8_750)
        ])
        with self.clock.beat():
            self.play(FadeTransform(c.control_name, c.control_label), FadeTransform(title, (title := top_text("대조군: 연말을 재는 눈금", 34))), run_time=1.0)
            self.play(Create(ticks), run_time=0.8)
            self.play(Flash(growth[1][0][0].get_center(), color=CONTROL, line_length=0.25, flash_radius=0.5), run_time=0.8)

        gap = DoubleArrow(rides(BEFORE_X + 0.45, CONTROL_BEFORE + 80), rides(BEFORE_X + 0.45, TREAT_BEFORE - 80),
                          color=MUTED, stroke_width=3, buff=0, tip_length=0.18)
        gap_tag = label("출발점이 다르다", 24, MUTED).next_to(gap, RIGHT, buff=0.2)
        with self.clock.beat():
            self.wait(2.0)
            self.play(Create(gap), FadeIn(gap_tag), run_time=1.0)
            self.wait(2.5)
            self.play(FadeTransform(title, (title := top_text("출발점이 다른데, 기준으로 삼아도 될까?", 34))), run_time=0.8)
