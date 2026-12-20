"""Scene 06: the story so far, three things to remember, the premise, and a preview of IPW.

Beats follow narration/06_summary.txt (16 paragraphs). until() offsets are
seconds into the beat, measured from pauses in the narration. The member
sizes in the last beat only illustrate "weights"; they are not IPW values.
"""

from manim import (
    Arrow, DashedVMobject, DOWN, FadeIn, FadeOut, GrowArrow, Indicate, LaggedStart, LEFT, RIGHT,
    RoundedRectangle, UP, VGroup, Write,
)

from videos.psm.shared.common import (
    BACKGROUND, CONTROL, EFFECT, GUIDE, INK, MUTED, PT, PT_BMI, PsmScene, UNMATCHED_PT, at, hollow, icon,
    label, member,
)
from videos.psm.shared.common import RoundedRectangle  # card-style boxes; overrides manim's


def box(lines, color=INK, size=26, width=None, weight="BOLD"):
    words = VGroup(*[label(s, size=size, color=color, weight=weight) for s in lines]).arrange(DOWN, buff=0.1)
    frame = RoundedRectangle(corner_radius=0.2, width=width or words.width + 0.5, height=words.height + 0.45,
                             color=color, stroke_width=2.5).move_to(words)
    return VGroup(frame, words)


def card(k, head, sub, x):
    frame = RoundedRectangle(corner_radius=0.25, width=4.25, height=3.6, color=GUIDE, stroke_width=2.5).move_to(at(x, 0.1))
    num = label(str(k), size=40, color=EFFECT, weight="BOLD").move_to(frame.get_top() + DOWN * 0.55)
    heading = VGroup(*[label(s, size=26, weight="BOLD") for s in head]).arrange(DOWN, buff=0.1).next_to(num, DOWN, buff=0.3)
    detail = VGroup(*[label(s, size=22, color=MUTED) for s in sub]).arrange(DOWN, buff=0.08).next_to(heading, DOWN, buff=0.3)
    return VGroup(frame, num, heading, detail)


def badge(text):
    word = label(text, size=28, color=BACKGROUND, weight="BOLD")
    plate = RoundedRectangle(corner_radius=0.18, width=word.width + 0.55, height=word.height + 0.3, color=EFFECT,
                             stroke_width=0).set_fill(EFFECT, opacity=1).move_to(word)
    return VGroup(plate, word)


class Summary(PsmScene):
    script = "06_summary"
    preview_durations = (2.7, 7.8, 6.3, 9.5, 6.0, 1.8, 12.0, 11.1, 10.6, 6.7, 12.4, 8.4, 9.1, 7.5, 6.0, 12.8)
    tail = 1.5

    def animate_explanation(self):
        # The frame scene 05 ends on.
        step = VGroup(label("4", size=30, color=EFFECT, weight="BOLD"), label("효과 계산", size=34, weight="BOLD")).arrange(RIGHT, buff=0.3)
        step.move_to(at(0, 2.6))
        result = label("+29%p", size=72, color=EFFECT, weight="BOLD").move_to(at(0, 0.4))
        tick = VGroup(icon("check", INK, height=0.36, stroke=4), label("균형 확인 후", size=26, weight="BOLD")).arrange(RIGHT, buff=0.15)
        stamp = VGroup(RoundedRectangle(corner_radius=0.2, width=tick.width + 0.5, height=tick.height + 0.3, color=INK, stroke_width=2.5).move_to(tick), tick)
        stamp.next_to(result, DOWN, buff=0.35)
        self.add(step, result, stamp)

        # Beat 1: the story so far.
        title = label("지금까지의 이야기", size=36, weight="BOLD").move_to(at(0, 3.0))
        with self.clock.beat():
            self.play(FadeOut(VGroup(step, result, stamp)), FadeIn(title, shift=DOWN * 0.1), run_time=0.9)

        # Beats 2-4: a timeline from -10%p to +29%p.
        xs = (-5.0, -1.7, 1.7, 5.0)
        nodes = VGroup(
            box(["단순 비교"], MUTED),
            box(["출발선이", "달랐다"], INK),
            box(["성향점수로", "짝짓기"], INK),
            box(["다시 비교"], EFFECT),
        )
        for n, x in zip(nodes, xs):
            n.move_to(at(x, 0.9))
        arrows = VGroup(*[Arrow(nodes[k].get_right(), nodes[k + 1].get_left(), color=GUIDE, stroke_width=4, buff=0.15)
                          for k in range(3)])
        naive = label("−10%p", size=40, color=MUTED, weight="BOLD").next_to(nodes[0], DOWN, buff=0.35)
        naive_note = label("PT가 효과 없어 보임", size=22, color=MUTED).next_to(naive, DOWN, buff=0.12)
        why = label("BMI 높을수록 PT 등록", size=22, color=MUTED).next_to(nodes[1], DOWN, buff=0.35)
        matched = label("+29%p", size=40, color=EFFECT, weight="BOLD").next_to(nodes[3], DOWN, buff=0.35)
        with self.clock.beat():
            t = self.now()
            self.until(t, 0.3)
            self.play(FadeIn(nodes[0], shift=UP * 0.1), run_time=0.6)
            self.until(t, 3.6)
            self.play(FadeIn(naive, shift=UP * 0.1), FadeIn(naive_note), run_time=0.7)
        with self.clock.beat():
            t = self.now()
            self.play(GrowArrow(arrows[0]), FadeIn(nodes[1], shift=RIGHT * 0.1), run_time=0.8)
            self.until(t, 1.9)
            self.play(FadeIn(why, shift=UP * 0.1), run_time=0.6)
        with self.clock.beat():
            t = self.now()
            self.play(GrowArrow(arrows[1]), FadeIn(nodes[2], shift=RIGHT * 0.1), run_time=0.8)
            self.until(t, 4.5)
            self.play(GrowArrow(arrows[2]), FadeIn(nodes[3], shift=RIGHT * 0.1), run_time=0.8)
            self.until(t, 6.6)
            self.play(FadeIn(matched, scale=1.2), run_time=0.7)

        # Beat 5: same data, opposite conclusions depending on who is compared.
        with self.clock.beat():
            t = self.now()
            moral = label("같은 데이터라도 누구와 비교하느냐에 따라 결론이 정반대", size=28, color=EFFECT, weight="BOLD").move_to(at(0, -2.1))
            self.play(Indicate(naive, color=INK), Indicate(matched, color=EFFECT), run_time=1.0)
            self.until(t, 1.5)
            self.play(FadeIn(moral, shift=UP * 0.1), run_time=0.7)

        story = VGroup(title, nodes, arrows, naive, naive_note, why, matched, moral)

        # Beat 6: three things to remember.
        remember = label("기억할 세 가지", size=36, weight="BOLD").move_to(at(0, 3.0))
        with self.clock.beat():
            self.play(FadeOut(story), FadeIn(remember, shift=DOWN * 0.1), run_time=0.8)

        # Beats 7-9: one card per point; the detail follows its second sentence.
        cards = VGroup(
            card(1, ["출발선이 다르면", "단순 비교는 틀릴 수 있다"], ["성향점수는 여러 조건을", "하나의 숫자로 묶어 준다"], -4.6),
            card(2, ["짝짓기와 균형 확인까지", "결과는 보지 않는다"], ["원하는 결론에 맞춰", "방법을 고르는 일을 막는다"], 0.0),
            card(3, ["결과가 누구에 대한", "답인지 밝힌다"], ["몇 명이 짝을 찾았고", "누가 빠졌는지 적는다"], 4.6),
        )
        for c, (head_cue, detail_cue) in zip(cards, ((1.1, 5.35), (1.45, 6.45), (1.0, 4.05))):
            with self.clock.beat():
                t = self.now()
                self.play(FadeIn(c[0]), FadeIn(c[1], scale=1.2), run_time=0.6)
                self.until(t, head_cue)
                self.play(FadeIn(c[2], shift=UP * 0.1), run_time=0.6)
                self.until(t, detail_cue)
                self.play(FadeIn(c[3], shift=UP * 0.1), run_time=0.6)

        # Beat 10: the premise again; PSM only balances what was recorded.
        premise = badge("전제").move_to(at(0, 2.9))
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(remember, cards)), FadeIn(premise, shift=DOWN * 0.1), run_time=0.8)
            self.until(t, 3.5)
            only = label("PSM은 기록에 남은 조건만 맞출 수 있다", size=30, weight="BOLD").next_to(premise, DOWN, buff=0.35)
            self.play(FadeIn(only, shift=DOWN * 0.1), run_time=0.7)

        # Beat 11: an unrecorded condition, like the will to lose weight, can still split the groups.
        will = box(["살을 빼려는 의지"], MUTED, size=26, weight="NORMAL")
        will = VGroup(DashedVMobject(will[0], num_dashes=34), will[1]).move_to(at(0, 0.55))
        unrecorded = label("기록 없음", size=20, color=MUTED).next_to(will, UP, buff=0.1)
        pt_node = box(["PT 등록"], PT).move_to(at(-3.6, -1.0))
        loss = box(["감량"], INK).move_to(at(3.6, -1.0))
        both = VGroup(
            Arrow(will.get_corner(DOWN + LEFT), pt_node.get_top(), color=MUTED, stroke_width=4, buff=0.12),
            Arrow(will.get_corner(DOWN + RIGHT), loss.get_top(), color=MUTED, stroke_width=4, buff=0.12),
        )
        with self.clock.beat():
            t = self.now()
            self.until(t, 0.5)
            self.play(FadeIn(will), FadeIn(unrecorded), run_time=0.8)
            self.until(t, 4.1)
            self.play(FadeIn(pt_node), FadeIn(loss), LaggedStart(GrowArrow(both[0]), GrowArrow(both[1]), lag_ratio=0.3), run_time=1.2)
            self.until(t, 9.3)
            still = label("성향점수가 같아도 출발선은 여전히 다를 수 있다", size=26, color=EFFECT).move_to(at(0, -2.2))
            self.play(FadeIn(still, shift=UP * 0.1), run_time=0.7)

        # Beat 12: always ask whether every important condition was recorded.
        with self.clock.beat():
            t = self.now()
            ask = VGroup(icon("clipboard-text", EFFECT, height=0.55),
                         label("결과에 영향을 주는 중요한 조건을 빠짐없이 기록했나?", size=28, color=EFFECT, weight="BOLD")).arrange(RIGHT, buff=0.2)
            ask.move_to(at(0, -2.2))
            self.until(t, 0.3)
            self.play(FadeOut(still), FadeIn(ask, shift=UP * 0.1), run_time=0.8)

        # Beat 13: not a full substitute for an experiment, but a good starting point.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(premise, only, will, unrecorded, pt_node, loss, both, ask)), run_time=0.7)
            not_rct = VGroup(label("PSM", size=40, weight="BOLD"), label("≠", size=40, color=MUTED),
                             VGroup(icon("dice", INK, height=0.55), label("무작위 실험", size=34, weight="BOLD")).arrange(RIGHT, buff=0.15))
            not_rct.arrange(RIGHT, buff=0.35).move_to(at(0, 1.2))
            self.play(FadeIn(not_rct, shift=DOWN * 0.1), run_time=0.7)
            self.until(t, 4.2)
            start = label("하지만 실험이 어려울 때, 공정한 비교에 다가가는 좋은 출발점", size=28, color=EFFECT, weight="BOLD").move_to(at(0, -0.4))
            self.play(FadeIn(start, shift=UP * 0.1), run_time=0.8)

        # Beat 14: one more thought; PSM drops whoever has no partner.
        row = VGroup(*[
            (hollow(member(b, PT), PT) if i in UNMATCHED_PT else member(b, PT)).move_to(at(-4.05 + 0.9 * i, 0.3))
            for i, b in enumerate(PT_BMI)
        ])
        alone = VGroup(*[row[i] for i in UNMATCHED_PT])
        row_name = label("PT 등록", size=30, color=PT, weight="BOLD").move_to(at(-5.75, 0.3))
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(not_rct, start)), run_time=0.6)
            self.play(FadeIn(row_name), LaggedStart(*[FadeIn(m, scale=0.7) for m in row], lag_ratio=0.05), run_time=1.0)
            self.until(t, 3.3)
            dropped = label("분석에서 빠진 3명", size=24, color=MUTED).next_to(alone, DOWN, buff=0.3)
            self.play(alone.animate.set_opacity(0.2), FadeIn(dropped, shift=UP * 0.1), run_time=0.8)

        # Beat 15: could we keep everyone and still level the starting line?
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(dropped), alone.animate.set_opacity(1), run_time=0.8)
            self.until(t, 2.3)
            question = label("아무도 빼지 않고 출발선을 맞출 수는 없을까?", size=32, color=EFFECT, weight="BOLD").move_to(at(0, 2.6))
            self.play(FadeIn(question, shift=DOWN * 0.1), run_time=0.8)

        # Beat 16: next time, weights instead of pairs; inverse probability weighting.
        with self.clock.beat():
            t = self.now()
            self.until(t, 4.0)
            sizes = (1.0, 0.85, 1.15, 0.9, 1.25, 0.8, 1.1, 1.35, 1.2, 1.45)
            filled = VGroup(*[member(b, PT).move_to(m) for b, m in zip(PT_BMI, row)])
            weight_note = label("크기 = 가중치", size=24, color=MUTED).next_to(row, DOWN, buff=0.55)
            self.play(*[m.animate.become(f.scale(s)) for m, f, s in zip(row, filled, sizes)], FadeIn(weight_note), run_time=1.4)
            self.until(t, 9.2)
            next_tag = label("다음 영상", size=26, color=MUTED).move_to(at(0, -1.45))
            ipw = label("역확률 가중치 (IPW)", size=44, color=EFFECT, weight="BOLD").next_to(next_tag, DOWN, buff=0.2)
            self.play(FadeOut(question), FadeIn(next_tag), Write(ipw), run_time=1.4)
