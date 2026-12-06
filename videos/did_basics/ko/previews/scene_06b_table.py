"""장면 06 B안 미리보기: 숫자가 2×2 표 칸으로 날아가 채워진다 (HJ 비교용, 본편에는 들어가지 않음)."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, Line, SurroundingRectangle, TransformFromCopy, VGroup,
)

from videos.did_basics.shared.common import (
    AFTER_X, BEFORE_X, BOLD, CONTROL, EFFECT, INK, MUTED, BasicsScene, at, label, measure, numeral, rides, top_text,
)
from videos.did_basics.shared.data import TREAT_AFTER, TREAT_BEFORE, WITHOUT_PROMO
from videos.did_basics.ko.scenes.scene_05_parallel_trends import parallel_mark
from videos.did_basics.ko.scenes.scene_06_net_effect import SHRINK, TOP, chart_state, token

COLS = [-3.9, -1.2, 1.2, 3.6]
ROWS = [-0.45, -1.2, -1.95, -2.85]


def cell(mob, r, c):
    return mob.move_to(at(COLS[c], ROWS[r]))


class NetEffectTable(BasicsScene):
    script = "06_net_effect_b"
    preview_durations = (11.7, 9.3, 22.2, 16.3)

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
        line = VGroup(token("12,000", INK, 40), token("−", INK, 40), token("11,000", INK, 40), token("=", INK, 40),
                      token("1,000", EFFECT, 40)).arrange(RIGHT, buff=0.2).to_edge(UP, buff=0.45)
        with self.clock.beat():
            self.play(FadeOut(VGroup(title, sub, marks, tag)), run_time=0.8)
            self.play(FadeIn(effect), run_time=1.0)
            self.play(FadeIn(line, shift=DOWN * 0.1), run_time=0.9)

        heads = VGroup(cell(label("기획전 전", 24, MUTED), 0, 1), cell(label("기획전", 24, MUTED), 0, 2),
                       cell(label("변화", 24, MUTED), 0, 3))
        names = VGroup(cell(label("참여 매장", 26, INK), 1, 0), cell(label("대조군", 26, CONTROL), 2, 0),
                       cell(label("차이", 26, EFFECT, BOLD), 3, 0))
        rules = VGroup(Line(at(-5.0, -0.8), at(4.6, -0.8), color=MUTED, stroke_width=1.5),
                       Line(at(-5.0, -2.42), at(4.6, -2.42), color=MUTED, stroke_width=1.5))
        with self.clock.beat():
            self.play(FadeOut(line), VGroup(chart, effect).animate.scale(SHRINK).move_to(TOP), run_time=1.2)
            self.play(FadeIn(heads), FadeIn(names), Create(rules), run_time=1.2)

        targets = [cell(numeral(TREAT_BEFORE, 34), 1, 1), cell(numeral(TREAT_AFTER, 34), 1, 2),
                   cell(numeral(8_000, 34, CONTROL), 2, 1), cell(numeral(9_000, 34, CONTROL), 2, 2)]
        sources = [c.treated_from[1], c.treated_to[1], c.control_from[1], c.control_to[1]]
        changes = VGroup(cell(numeral(2_000, 34, INK, sign=True), 1, 3), cell(numeral(1_000, 34, CONTROL, sign=True), 2, 3))
        notes = VGroup(label("기획전 + 연말", 20, MUTED).next_to(changes[0], RIGHT, buff=0.25),
                       label("연말", 20, CONTROL).next_to(changes[1], RIGHT, buff=0.25))
        answer = cell(numeral(1_000, 38, EFFECT), 3, 3)
        box = SurroundingRectangle(answer, color=EFFECT, buff=0.12)
        with self.clock.beat():
            for src, dst in zip(sources[:2], targets[:2]):
                self.play(TransformFromCopy(src, dst, path_arc=-0.5), run_time=0.8)
            self.play(FadeIn(changes[0], shift=LEFT * 0.2), run_time=0.7)
            self.wait(1.2)
            for src, dst in zip(sources[2:], targets[2:]):
                self.play(TransformFromCopy(src, dst, path_arc=-0.5), run_time=0.8)
            self.play(FadeIn(changes[1], shift=LEFT * 0.2), run_time=0.7)
            self.wait(2.5)
            self.play(TransformFromCopy(VGroup(changes), answer), run_time=1.0)
            self.play(Create(box), run_time=0.6)
            self.wait(3.0)
            self.play(FadeIn(notes), run_time=0.8)

        with self.clock.beat():
            self.wait(1.0)
            over = label("전후의 차이", 20, MUTED).next_to(heads[2], UP, buff=0.12)
            side = label("집단 사이의 차이", 20, EFFECT).next_to(box, RIGHT, buff=0.3)
            self.play(FadeIn(over), FadeIn(side), run_time=0.9)
            self.wait(2.0)
            self.play(FadeIn(label("이중차분법 (DID)", 34, INK, BOLD).move_to(at(0, 0.3)), shift=DOWN * 0.1), run_time=1.0)
