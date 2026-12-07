from manim import (
    BOLD, DOWN, LEFT, RIGHT, UP, Create, DashedLine, DashedVMobject, Dot, FadeIn, FadeOut, FadeTransform, Line, Rectangle,
    VGroup, VMobject,
)

from videos.did_basics.shared.common import (
    BOLD, CONTROL, EFFECT, GUIDE, INK, MUTED, WARN, BasicsScene, at, label, measure, numeral, top_text,
)
from videos.did_basics.shared.data import (
    BROKEN_PRE_WEEKLY, CONTROL_AFTER, CONTROL_BEFORE, CONTROL_POST_WEEKLY, CONTROL_PRE_WEEKLY, TREAT_POST_WEEKLY,
    TREAT_PRE_WEEKLY, WITHOUT_PROMO_POST_WEEKLY,
)
from videos.did_basics.ko.scenes.scene_07_broken_assumption import X0, X1, SY

XS = [-5.6 + i * 1.05 for i in range(10)]


def wy(v):
    return -2.25 + (v - 3_500) * 0.00165


def wp(i, v):
    return at(XS[i], wy(v))


def polyline(points, color, width=3.6):
    return VMobject(color=color, stroke_width=width).set_points_as_corners(points)


def series(values, start, color, dashed=False):
    pts = [wp(start + k, v) for k, v in enumerate(values)]
    line = polyline(pts, color)
    if dashed:
        line = DashedVMobject(line, num_dashes=6 * len(values), dashed_ratio=0.55)
    dots = VGroup(*[Dot(p, radius=0.06, color=color) for p in pts])
    return VGroup(line, dots)


class PreTrends(BasicsScene):
    script = "08_pre_trends"
    preview_durations = (13.0, 18.3, 17.9)

    def animate_explanation(self):
        from videos.did_basics.ko.scenes.scene_07_broken_assumption import end_state
        self.add(end_state())

        rule = Line(at(XS[0] - 0.4, -2.6), at(XS[-1] + 0.4, -2.6), color=GUIDE, stroke_width=2.2)
        weeks = VGroup(*[label(t, 20, MUTED).move_to(at(x, -2.9)) for t, x in
                         zip(["−8", "−7", "−6", "−5", "−4", "−3", "−2", "−1", "+1", "+2"], XS)])
        split_x = (XS[7] + XS[8]) / 2
        split = DashedLine(at(split_x, -2.6), at(split_x, 2.3), dash_length=0.1, color=MUTED, stroke_width=2)
        start_tag = label("기획전 시작", 22, MUTED).next_to(split, UP, buff=0.1)
        unit = label("주별 예약 건수", 22, MUTED).move_to(at(-6.75, 2.75), aligned_edge=LEFT)
        axis = VGroup(rule, weeks, split, start_tag, unit)
        with self.clock.beat():
            self.play(FadeOut(VGroup(*self.mobjects)), run_time=0.9)
            self.play(Create(rule), FadeIn(weeks), FadeIn(unit), run_time=1.0)
            self.play(Create(split), FadeIn(start_tag), FadeIn(top_text("기획전 전 8주를 펼쳐 보면", 34)), run_time=1.0)
            self.wait(2.0)
            seen = label("기획전 전: 볼 수 있다", 26, INK).move_to(at((XS[0] + XS[7]) / 2, 0.2))
            unseen = VGroup(label("?", 48, INK, BOLD), label("참여하지 않았더라면:\n볼 수 없다", 22, MUTED)).arrange(DOWN, buff=0.15)
            unseen.move_to(at((XS[8] + XS[9]) / 2, 0.2))
            self.play(FadeIn(unseen), run_time=0.8)
            self.wait(1.5)
            self.play(FadeIn(seen), run_time=0.8)

        pre_c = series(CONTROL_PRE_WEEKLY, 0, CONTROL)
        pre_t = series(TREAT_PRE_WEEKLY, 0, INK)
        gaps = VGroup(*[Line(wp(i, c_), wp(i, t), color=MUTED, stroke_width=2).set_opacity(0.7)
                        for i, (t, c_) in enumerate(zip(TREAT_PRE_WEEKLY, CONTROL_PRE_WEEKLY))])
        names = VGroup(label("참여 매장", 22, INK).next_to(wp(0, TREAT_PRE_WEEKLY[0]), UP, buff=0.2),
                       label("대조군", 22, CONTROL).next_to(wp(0, CONTROL_PRE_WEEKLY[0]), DOWN, buff=0.2))
        post_c = series([CONTROL_PRE_WEEKLY[-1]] + CONTROL_POST_WEEKLY, 7, CONTROL)
        post_t = series([TREAT_PRE_WEEKLY[-1]] + TREAT_POST_WEEKLY, 7, INK)
        cf = series([TREAT_PRE_WEEKLY[-1]] + WITHOUT_PROMO_POST_WEEKLY, 7, INK, dashed=True)
        steady = label("간격이 거의 일정", 24, MUTED).move_to(at(-2.0, 0.85))
        with self.clock.beat():
            self.play(FadeOut(seen), FadeOut(unseen), run_time=0.6)
            self.play(Create(pre_c), Create(pre_t), FadeIn(names), run_time=2.4)
            self.wait(1.5)
            self.play(Create(gaps, lag_ratio=0.15), FadeIn(steady), run_time=1.6)
            self.wait(3.5)
            self.play(Create(post_c), Create(post_t), run_time=1.4)
            self.cue("swoosh")
            self.play(Create(cf), run_time=1.0)

        broken = series(BROKEN_PRE_WEEKLY, 0, WARN, dashed=True)
        broken_tag = label("기획전 전부터 간격이 벌어졌다면?", 24, WARN).move_to(at(-2.6, 1.95))
        area = Rectangle(width=XS[9] - XS[8] + 0.9, height=4.6).move_to(at((XS[8] + XS[9]) / 2, -0.1))
        area.set_stroke(width=0).set_fill(WARN, 0.12)
        event = label("같은 기간\n참여 매장에만\n다른 행사?", 22, WARN).move_to(at((XS[8] + XS[9]) / 2, -1.65))
        with self.clock.beat():
            self.play(FadeOut(steady), Create(broken), FadeIn(broken_tag), run_time=1.6)
            self.wait(3.0)
            self.play(FadeOut(broken), FadeOut(broken_tag), run_time=0.8)
            self.wait(1.2)
            self.play(FadeIn(area), FadeIn(event), run_time=1.0)
            self.wait(1.5)
            self.play(FadeIn(label("근거일 뿐, 증명은 아니다", 30, INK, BOLD).move_to(at(-2.0, 1.95))), run_time=0.9)
