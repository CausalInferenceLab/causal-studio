from manim import (
    DOWN, LEFT, RIGHT, UP, Create, DashedLine, FadeIn, FadeOut, FadeTransform, Line, Polygon, Rectangle,
    ReplacementTransform, ValueTracker, VGroup, always_redraw,
)

from videos.did_basics.shared.common import (
    BOLD, EFFECT, INK, MUTED, BasicsScene, at, estimate, goal_card, label, numeral, top_text,
)

WOBBLE_END = 10_600


def store_icon(scale=1.0):
    """미니멀한 매장 아이콘: 지붕(차양) + 몸체 + 문."""
    body = Rectangle(width=1.1, height=0.75).set_stroke(INK, 3)
    roof = Polygon([-0.68, 0.375, 0], [0.68, 0.375, 0], [0.55, 0.72, 0], [-0.55, 0.72, 0]).set_stroke(INK, 3)
    door = Rectangle(width=0.28, height=0.42).set_stroke(INK, 2.5).move_to(body.get_bottom() + UP * 0.21)
    return VGroup(body, roof, door).scale(scale)


class WhatWeWant(BasicsScene):
    script = "02_what_we_want"
    preview_durations = (8.1, 16.6, 10.6, 13.3)

    def animate_explanation(self):
        c = self.chart
        goal = goal_card()
        mark = label("?", 64, EFFECT, BOLD).next_to(c.treat_growth[1], UP, buff=0.25)
        self.add(c.frame, c.treated, c.treat_growth, mark, goal)
        question = top_text("무엇과 비교해야 할까?", 36)

        shop = store_icon().move_to(at(0, -0.2))
        shop_tag = label("같은 매장", 26, MUTED).next_to(shop, DOWN, buff=0.3)
        with self.clock.beat():
            self.play(FadeOut(VGroup(goal, c.treat_growth, mark, c.frame, c.treated)), run_time=0.9)
            self.play(FadeIn(question, shift=DOWN * 0.1), run_time=0.7)
            self.wait(1.6)
            self.play(FadeIn(shop, scale=0.8), FadeIn(shop_tag), run_time=0.9)

        # 두 세계: 매장에서 시간선이 두 갈래로 갈라진다
        fork = at(-2.4, -0.2)
        stem = Line(at(-4.4, -0.2), fork, color=INK, stroke_width=4)
        up_end, down_end = at(3.2, 1.5), at(3.2, -1.9)
        joined = Line(fork, up_end, color=INK, stroke_width=4)
        missed = DashedLine(fork, down_end, dash_length=0.16, color=MUTED, stroke_width=4)
        up_tag = VGroup(label("참여한 세계", 26, INK, BOLD), label("예약", 22, MUTED)).arrange(DOWN, buff=0.08)
        up_tag[1].add(numeral(12_000, 30).next_to(up_tag[1], RIGHT, buff=0.12))
        up_tag.next_to(up_end, RIGHT, buff=0.25)
        down_tag = VGroup(label("참여하지 않은 세계", 26, MUTED, BOLD), label("예약 ?", 24, MUTED)).arrange(DOWN, buff=0.08)
        down_tag.next_to(down_end, RIGHT, buff=0.25)
        formula = top_text("효과  =  실제 예약  −  참여하지 않았더라면 발생했을 예약", 30)

        path, point = estimate(11_000, text=label("?", 40, INK, BOLD))
        actual_tag = label("참여한 세계 (실제)", 24, INK).next_to(c.treated_to, UP, buff=0.25)
        other_tag = label("참여하지 않은 세계", 24, MUTED).next_to(point, DOWN, buff=0.3).shift(RIGHT * 0.2)
        with self.clock.beat():
            self.play(shop.animate.scale(0.75).move_to(at(-5.0, -0.2)), shop_tag.animate.next_to(at(-5.0, -0.75), DOWN, buff=0.1),
                      run_time=0.9)
            self.play(Create(stem), run_time=0.6)
            self.play(Create(joined), Create(missed), run_time=1.2)
            self.cue("swoosh")
            self.play(FadeIn(up_tag, shift=LEFT * 0.1), FadeIn(down_tag, shift=LEFT * 0.1), run_time=0.8)
            self.wait(3.0)
            self.play(FadeTransform(question, formula), run_time=1.0)
            self.wait(1.2)
            # 두 갈래가 그래프의 실선과 점선으로 바뀐다
            self.play(FadeOut(VGroup(stem, up_tag, down_tag, shop_tag)), FadeIn(c.frame),
                      ReplacementTransform(shop, c.treated_from),
                      ReplacementTransform(joined, c.treated_line), ReplacementTransform(missed, path),
                      run_time=1.6)
            self.cue("swoosh")
            self.play(FadeIn(c.treated_to), FadeIn(point), FadeIn(c.treated_name), FadeIn(actual_tag), FadeIn(other_tag),
                      run_time=0.8)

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
                self.play(level.animate.set_value(target), run_time=1.5)
