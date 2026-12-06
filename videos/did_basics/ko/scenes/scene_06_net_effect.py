from manim import (
    DOWN, LEFT, RIGHT, UP, Brace, Create, FadeIn, FadeOut, FadeTransform, Line, SurroundingRectangle,
    TransformFromCopy, VGroup,
)

from videos.did_basics.shared.common import (
    AFTER_X, BEFORE_X, BOLD, CONTROL, EFFECT, INK, MUTED, NUM, BasicsScene, Chart, at, label, measure, numeral, top_text,
)
from videos.did_basics.shared.data import (
    CONTROL_AFTER, CONTROL_BEFORE, CONTROL_CHANGE, NET_EFFECT, TREAT_AFTER, TREAT_BEFORE, TREAT_CHANGE, WITHOUT_PROMO,
)
from videos.did_basics.ko.scenes.scene_05_parallel_trends import parallel_mark
from videos.did_basics.shared.common import rides

SHRINK = 0.5
TOP = at(0.0, 2.15)


def chart_state(c):
    """장면 05가 끝난 그래프: 참여 매장, 대조군, 두 개의 +1,000, 점선."""
    c.control_name.become(c.control_label)
    growth = measure(CONTROL_BEFORE, CONTROL_AFTER, CONTROL, note="연말 흐름")
    lifted = measure(TREAT_BEFORE, WITHOUT_PROMO, CONTROL)
    path, point = c.counterfactual
    return VGroup(c.frame, c.treated, c.control, growth, lifted, path, point)


def token(text, color=INK, size=46):
    from manim import Text
    return Text(text, font=NUM, font_size=size, color=color)


def formula_parts():
    parts = [token("("), token("12,000"), token("−"), token("10,000"), token(")"), token("−"),
             token("("), token("9,000", CONTROL), token("−"), token("8,000", CONTROL), token(")")]
    row = VGroup(*parts).arrange(RIGHT, buff=0.16).move_to(at(0, -0.95))
    result = VGroup(token("="), token("2,000"), token("−"), token("1,000", CONTROL), token("="), token("1,000", EFFECT)).arrange(RIGHT, buff=0.2)
    result.next_to(row, DOWN, buff=1.3)
    return row, result


def final_layout():
    """장면 06이 끝난 화면 (장면 07이 이어받는다)."""
    c = Chart()
    chart = chart_state(c)
    effect = measure(WITHOUT_PROMO, TREAT_AFTER, EFFECT, note="순증분", note_side=UP)
    group = VGroup(chart, effect).scale(SHRINK).move_to(TOP)
    row, result = formula_parts()
    first, second = VGroup(*row[0:5]), VGroup(*row[6:11])
    b1, b2 = Brace(first, DOWN, color=INK), Brace(second, DOWN, color=CONTROL)
    t1 = label("기획전 + 연말", 24, INK).next_to(b1, DOWN, buff=0.1)
    t2 = label("연말", 24, CONTROL).next_to(b2, DOWN, buff=0.1)
    box = SurroundingRectangle(result[-1], color=EFFECT, buff=0.12)
    name = label("이중차분법 (DID)", 34, INK, BOLD).move_to(at(0, 0.3))
    over = VGroup(label("전후의 차이", 20, MUTED).next_to(first, UP, buff=0.12),
                  label("전후의 차이", 20, MUTED).next_to(second, UP, buff=0.12))
    return dict(chart=chart, effect=effect, group=group, row=row, result=result, braces=VGroup(b1, b2, t1, t2),
                box=box, name=name, over=over)


class NetEffect(BasicsScene):
    script = "06_net_effect"
    preview_durations = (11.5, 13.2, 19.6, 15.9)

    def animate_explanation(self):
        c = self.chart
        chart = chart_state(c)
        path, point = c.counterfactual
        tag = label("참여하지 않았더라면", 24, INK).next_to(point, DOWN, buff=0.2).shift(LEFT * 0.4)
        marks = VGroup(parallel_mark(rides(BEFORE_X, TREAT_BEFORE), rides(AFTER_X, WITHOUT_PROMO), INK),
                       parallel_mark(c.control_line.get_start(), c.control_line.get_end(), CONTROL))
        title = top_text("평행추세 가정", 40, INK, BOLD)
        sub = label("높이는 달라도 된다, 늘어난 폭만 같으면", 26, MUTED).next_to(title, DOWN, buff=0.2)
        self.add(chart, tag, marks, title, sub)

        effect = measure(WITHOUT_PROMO, TREAT_AFTER, EFFECT, note="순증분", note_side=UP)
        with self.clock.beat():
            self.play(FadeOut(VGroup(title, sub, marks, tag)), run_time=0.8)
            self.play(FadeIn(effect), run_time=1.0)
            line = VGroup(token("12,000", INK, 40), token("−", INK, 40), token("11,000", INK, 40), token("=", INK, 40),
                          token("1,000", EFFECT, 40)).arrange(RIGHT, buff=0.2).to_edge(UP, buff=0.45)
            self.play(FadeIn(line, shift=DOWN * 0.1), run_time=0.9)

        target = final_layout()
        group = VGroup(chart, effect)
        row, result = formula_parts()
        sources = [c.treated_to[1], c.treated_from[1], c.control_to[1], c.control_from[1]]
        with self.clock.beat():
            self.play(FadeOut(line), group.animate.scale(SHRINK).move_to(TOP), run_time=1.2)
            frame = VGroup(row[0], row[2], row[4], row[5], row[6], row[8], row[10])
            self.play(FadeIn(frame), run_time=0.7)
            for src, dst in zip(sources, (row[1], row[3], row[7], row[9])):
                self.play(TransformFromCopy(src, dst, path_arc=-0.6), run_time=0.9)
            self.wait(1.0)
            self.play(FadeIn(result[:4], shift=UP * 0.1), run_time=0.9)
            self.play(FadeIn(result[4:], shift=UP * 0.1), run_time=0.7)

        braces = target["braces"]
        with self.clock.beat():
            self.wait(1.5)
            self.play(Create(braces[0]), FadeIn(braces[2]), run_time=1.0)
            self.wait(2.5)
            self.play(Create(braces[1]), FadeIn(braces[3]), run_time=1.0)
            self.wait(3.0)
            strike = VGroup(
                Line(braces[2][-2:].get_left(), braces[2][-2:].get_right(), color=WARN_COLOR, stroke_width=4),
                Line(braces[3].get_left(), braces[3].get_right(), color=WARN_COLOR, stroke_width=4),
            )
            self.play(Create(strike), run_time=1.0)
            self.play(Create(target["box"]), run_time=0.8)
            self.play(FadeOut(strike), run_time=0.6)

        with self.clock.beat():
            self.wait(1.0)
            self.play(FadeIn(target["over"]), run_time=0.9)
            self.wait(2.0)
            self.play(FadeIn(target["name"], shift=DOWN * 0.1), run_time=1.0)


from videos.did_basics.shared.common import WARN as WARN_COLOR  # noqa: E402
