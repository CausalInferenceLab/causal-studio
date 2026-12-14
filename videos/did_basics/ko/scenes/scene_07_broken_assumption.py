from manim import (
    DOWN, LEFT, RIGHT, UP, Create, Dot, FadeIn, FadeOut, FadeTransform, Line, RoundedRectangle, ValueTracker,
    VGroup, always_redraw,
)

from videos.did_basics.shared.common import (
    AFTER_X, BOLD, CONTROL, EFFECT, INK, MEASURE_X, MUTED, WARN, BasicsScene, Chart, at, estimate, label, measure,
    numeral, top_text,
)
from videos.did_basics.shared.data import (
    CONTROL_AFTER, CONTROL_BEFORE, NET_EFFECT, SLIDER_MAX, SLIDER_MIN, TREAT_AFTER, TREAT_BEFORE, true_effect,
)
from videos.did_basics.ko.scenes.scene_06_net_effect import final_layout

X0, X1, SY = -1.2, 3.0, -3.55


def step_to(scene, g, target, step_time=0.3):
    """조절 막대를 100건씩 움직이며 매 칸 틱 소리 위치를 기록한다."""
    current = round(g.get_value())
    step = 100 if target > current else -100
    for value in range(current + step, target + step, step):
        scene.cue("tick")
        scene.play(g.animate.set_value(value), run_time=step_time)


def slider_x(g):
    return X0 + (g - SLIDER_MIN) / (SLIDER_MAX - SLIDER_MIN) * (X1 - X0)


def did_box():
    box = VGroup(label("DID의 답", 22, MUTED), numeral(NET_EFFECT, 34, INK)).arrange(DOWN, buff=0.12)
    frame = RoundedRectangle(width=box.width + 0.5, height=box.height + 0.35, corner_radius=0.12,
                             color=MUTED, stroke_width=2).move_to(box)
    return VGroup(frame, box).move_to(at(-5.45, 1.85))


def gap_text():
    return VGroup(label("진짜 효과보다", 24, WARN), numeral(NET_EFFECT - true_effect(1_600), 34, WARN, sign=True),
                  label("부풀려진 셈", 24, WARN)).arrange(RIGHT, buff=0.15)


def end_state():
    """장면 07의 마지막 화면 (g = 1,600)."""
    c = Chart()
    c.control_name.become(c.control_label)
    g = 1_600
    growth = measure(CONTROL_BEFORE, CONTROL_AFTER, CONTROL, note="연말 흐름")
    line = VGroup(*estimate(TREAT_BEFORE + g))
    bar = measure(TREAT_BEFORE + g, TREAT_AFTER, EFFECT, note="진짜 효과")
    track = Line(at(X0, SY), at(X1, SY), color=MUTED, stroke_width=3)
    ends = VGroup(numeral(SLIDER_MIN, 22, MUTED).next_to(track, LEFT, buff=0.2),
                  numeral(SLIDER_MAX, 22, MUTED).next_to(track, RIGHT, buff=0.2))
    name = label("참여하지 않았더라도 늘었을 폭", 22, MUTED).next_to(ends[0], LEFT, buff=0.3)
    knob = Dot(at(slider_x(g), SY), radius=0.11, color=INK)
    read = numeral(g, 24, INK).next_to(at(slider_x(g), SY), UP, buff=0.18)
    did = did_box()
    gap = gap_text().next_to(did, RIGHT, buff=0.35)
    title = top_text("답은 가정만큼만 정확하다", 36, INK, BOLD)
    return VGroup(c.time_rule, c.treated, c.control, growth, line, bar, track, ends, name, knob, read, did, gap, title)


class BrokenAssumption(BasicsScene):
    script = "07_broken_assumption"
    preview_durations = (11.9, 11.3, 15.9, 15.0)

    def animate_explanation(self):
        lay = final_layout()
        self.add(lay["group"], lay["row"], lay["result"], lay["braces"], lay["box"], lay["name"], lay["over"])

        c = self.chart
        c.control_name.become(c.control_label)
        growth = measure(CONTROL_BEFORE, CONTROL_AFTER, CONTROL, note="연말 흐름")
        base = VGroup(c.frame, c.treated, c.control, growth)
        question = top_text("원래 더 빠르게 늘어나는 매장이었다면?", 34)
        with self.clock.beat():
            self.play(FadeOut(VGroup(lay["row"], lay["result"], lay["braces"], lay["box"], lay["name"], lay["over"])), run_time=0.8)
            self.play(FadeTransform(lay["group"], base), run_time=1.2)
            g = ValueTracker(SLIDER_MIN)
            line = always_redraw(lambda: VGroup(*estimate(TREAT_BEFORE + round(g.get_value()))))
            self.play(FadeIn(line), FadeIn(question, shift=DOWN * 0.1), run_time=0.9)

        def effect_bar():
            low = TREAT_BEFORE + round(g.get_value())
            if TREAT_AFTER - low < 40:
                return VGroup(label("효과 0", 26, EFFECT).move_to(at(MEASURE_X + 0.9, 1.6)))
            return measure(low, TREAT_AFTER, EFFECT, note="진짜 효과")

        bar = always_redraw(effect_bar)
        track = Line(at(X0, SY), at(X1, SY), color=MUTED, stroke_width=3)
        ends = VGroup(numeral(SLIDER_MIN, 22, MUTED).next_to(track, LEFT, buff=0.2),
                      numeral(SLIDER_MAX, 22, MUTED).next_to(track, RIGHT, buff=0.2))
        name = label("참여하지 않았더라도 늘었을 폭", 22, MUTED).next_to(ends[0], LEFT, buff=0.3)
        knob = always_redraw(lambda: Dot(at(slider_x(g.get_value()), SY), radius=0.11, color=INK))
        read = always_redraw(lambda: numeral(round(g.get_value() / 10) * 10, 24, INK).next_to(at(slider_x(g.get_value()), SY), UP, buff=0.18))
        with self.clock.beat():
            self.play(FadeOut(c.dates), FadeOut(c.unit), Create(track), FadeIn(ends), FadeIn(name), FadeIn(knob), FadeIn(read), run_time=1.0)
            self.play(FadeIn(bar), run_time=0.8)

        did = did_box()
        with self.clock.beat():
            self.play(FadeIn(did), run_time=0.7)
            step_to(self, g, 1_600)
            self.wait(4.5)
            step_to(self, g, SLIDER_MAX)

        gap = gap_text().next_to(did, RIGHT, buff=0.35)
        with self.clock.beat():
            step_to(self, g, 1_600)
            self.play(FadeIn(gap, shift=UP * 0.1), run_time=0.8)
            self.wait(4.0)
            self.play(FadeTransform(question, top_text("답은 가정만큼만 정확하다", 36, INK, BOLD)), run_time=0.9)
