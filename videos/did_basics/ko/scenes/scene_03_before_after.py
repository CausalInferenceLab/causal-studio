from manim import Circle, ReplacementTransform, RoundedRectangle, FadeTransform, DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, Rectangle, ReplacementTransform, Transform, ValueTracker, VGroup, always_redraw

from videos.did_basics.shared.common import BACKGROUND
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


def december():
    """12월 달력 + 송년회·크리스마스 표시 + 예약 상승 화살표."""
    card = RoundedRectangle(width=4.2, height=3.6, corner_radius=0.18).set_stroke(MUTED, 2.5).set_fill(BACKGROUND, 1)
    head = label("12월", 32, INK, BOLD).move_to(card.get_top() + DOWN * 0.38)
    cells = VGroup()
    for k in range(31):
        r, col = divmod(k + 1, 7)                      # 12월 1일 = 월요일 자리(가상의 달력)
        cell = label(str(k + 1), 18, MUTED).move_to(card.get_top() + DOWN * (0.95 + r * 0.5) + RIGHT * (-1.6 + col * 0.53))
        cells.add(cell)
    legend_x = card.get_right() + RIGHT * 0.45
    party = VGroup(Circle(radius=0.2, color=CONTROL, stroke_width=3).move_to(cells[19]),
                   label("20일  송년회", 24, CONTROL).move_to(legend_x + UP * 0.95, aligned_edge=LEFT))
    xmas = VGroup(Circle(radius=0.2, color=CONTROL, stroke_width=3).move_to(cells[24]),
                  label("25일  크리스마스", 24, CONTROL).move_to(legend_x + UP * 0.4, aligned_edge=LEFT))
    rise = VGroup(Arrow(DOWN * 0.6, UP * 0.6, color=CONTROL, stroke_width=10, max_tip_length_to_length_ratio=0.25),
                  label("예약 ↑", 30, CONTROL, BOLD))
    rise[1].next_to(rise[0], RIGHT, buff=0.2)
    rise.move_to(legend_x + DOWN * 0.75, aligned_edge=LEFT)
    group = VGroup(card, head, cells, party, xmas, rise)
    return group.move_to(at(-0.4, -0.1)).set_z_index(5)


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
            self.cue("swoosh")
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
        calendar = december()
        chart_now = VGroup(c.frame, c.treated, flat, effect)
        with self.clock.beat():
            self.play(FadeTransform(title, (title := top_text("연말에는 기획전과 상관없이 늘지 않을까?", 34))), run_time=0.8)
            self.play(chart_now.animate.set_opacity(0.15), FadeIn(calendar[0:3], shift=UP * 0.15), run_time=1.0)
            self.wait(1.0)
            self.play(FadeIn(calendar[3], scale=1.3), run_time=0.6)      # 송년회
            self.play(FadeIn(calendar[4], scale=1.3), run_time=0.6)      # 크리스마스
            self.play(FadeIn(calendar[5], shift=UP * 0.3), run_time=0.8)  # 예약 ↑
            self.wait(1.2)
            # 달력이 그래프의 '연말' 화살표로 바뀐다
            self.play(chart_now.animate.set_opacity(1.0), ReplacementTransform(calendar, VGroup(season, season_tag)), run_time=1.4)

        boundary = ValueTracker(11_000)
        bar = always_redraw(lambda: split_bar(boundary.get_value()))
        with self.clock.beat():
            self.play(FadeOut(effect[1][1:]), FadeIn(bar), run_time=1.0)
            for target in (10_500, 11_500, 10_800, 11_200):
                self.play(boundary.animate.set_value(target), run_time=1.3)
            self.play(FadeTransform(title, (title := top_text("두 몫을 어떻게 나눌까?", 34))), run_time=0.8)
