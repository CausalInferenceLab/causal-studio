import numpy as np
from manim import FadeTransform, DOWN, LEFT, RIGHT, UP, Create, DashedLine, DoubleArrow, FadeIn, FadeOut, Indicate, Line, Transform, TransformFromCopy, VGroup

from videos.did_basics.shared.common import cf_tag
from videos.did_basics.shared.common import (
    AFTER_X, BEFORE_X, BOLD, CONTROL, INK, MEASURE_X, MUTED, BasicsScene, at, label, measure, rides, top_text,
)
from videos.did_basics.shared.data import CONTROL_AFTER, CONTROL_BEFORE, CONTROL_CHANGE, TREAT_BEFORE, WITHOUT_PROMO


def parallel_mark(start, end, color):
    """선분 위 62% 지점에 평행 표시(짧은 빗금 두 개)."""
    start, end = np.array(start), np.array(end)
    direction = (end - start) / np.linalg.norm(end - start)
    normal = np.array([-direction[1], direction[0], 0.0])
    mid = start + 0.62 * (end - start)
    return VGroup(*[
        Line(mid + k * 0.12 * direction - 0.14 * normal, mid + k * 0.12 * direction + 0.14 * normal, color=color, stroke_width=3)
        for k in (-1, 1)
    ])


class ParallelTrends(BasicsScene):
    script = "05_parallel_trends"
    preview_durations = (8.5, 16.8, 17.5, 11.8)

    def animate_explanation(self):
        c = self.chart
        growth = measure(CONTROL_BEFORE, CONTROL_AFTER, CONTROL, note="연말 흐름")
        ticks = VGroup(*[
            Line(at(MEASURE_X - 0.07, rides(0, v)[1]), at(MEASURE_X + 0.07, rides(0, v)[1]), color=CONTROL, stroke_width=2.6)
            for v in (8_250, 8_500, 8_750)
        ])
        gap = DoubleArrow(rides(BEFORE_X + 0.45, CONTROL_BEFORE + 80), rides(BEFORE_X + 0.45, TREAT_BEFORE - 80),
                          color=MUTED, stroke_width=3, buff=0, tip_length=0.18)
        gap_tag = label("출발점이 다르다", 24, MUTED).next_to(gap, RIGHT, buff=0.2)
        title = top_text("출발점이 다른데, 기준으로 삼아도 될까?", 34)
        c.control_name.become(c.control_label)
        self.add(c.frame, c.treated, c.control, growth, ticks, gap, gap_tag, title)

        with self.clock.beat():
            self.play(FadeOut(gap), FadeOut(gap_tag), FadeOut(ticks),
                      FadeTransform(title, (title := top_text("높이가 아니라, 늘어난 폭", 36, INK, BOLD))), run_time=1.0)
            self.play(Indicate(growth[1], color=CONTROL, scale_factor=1.15), run_time=1.2)

        offset = rides(BEFORE_X, TREAT_BEFORE) - rides(BEFORE_X, CONTROL_BEFORE)
        slope = c.control_line.copy().set_stroke(width=6)
        moved = slope.copy().shift(offset)
        guide = DashedLine(rides(BEFORE_X, CONTROL_BEFORE), rides(BEFORE_X, TREAT_BEFORE), dash_length=0.1, color=CONTROL, stroke_width=2)
        lifted = measure(TREAT_BEFORE, WITHOUT_PROMO, CONTROL)
        path, point = c.counterfactual
        with self.clock.beat():
            self.wait(1.0)
            self.play(Create(guide), run_time=0.7)
            self.cue("swoosh")
            self.play(TransformFromCopy(slope, moved),
                      TransformFromCopy(VGroup(growth[0], growth[1][0], growth[1][1]), VGroup(lifted[0], lifted[1][0], lifted[1][1])),
                      run_time=2.2)
            self.wait(2.0)
            self.play(FadeIn(point, scale=0.8), run_time=0.7)
            self.play(Create(path), FadeOut(moved), FadeOut(guide), run_time=1.2)
            tag = cf_tag(point)
            self.play(FadeIn(tag), run_time=0.6)

        marks = VGroup(
            parallel_mark(rides(BEFORE_X, TREAT_BEFORE), rides(AFTER_X, WITHOUT_PROMO), INK),
            parallel_mark(c.control_line.get_start(), c.control_line.get_end(), CONTROL),
        )
        with self.clock.beat():
            self.wait(1.5)
            self.play(FadeTransform(title, (title := top_text("평행추세 가정", 40, INK, BOLD))), run_time=0.9)
            sub = label("참여하지 않았더라면, 대조군과 같은 폭으로 늘었을 것", 26, MUTED).next_to(title, DOWN, buff=0.2)
            self.play(FadeIn(sub), run_time=0.8)
            self.wait(3.0)
            self.play(Create(marks), Indicate(path, color=INK), Indicate(c.control_line, color=CONTROL), run_time=1.6)

        with self.clock.beat():
            self.wait(1.0)
            note = label("높이는 달라도 된다, 늘어난 폭만 같으면", 26, MUTED).move_to(sub)
            self.play(FadeTransform(sub, note), run_time=0.9)
