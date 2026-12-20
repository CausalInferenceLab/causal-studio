"""Scene 06: the story so far, three things to remember, the premise, and a preview of IPW.

Beats follow narration/06_summary.txt (16 paragraphs). until() offsets are
seconds into the beat, measured from pauses in the English narration. The member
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
from videos.psm.shared.common import use_language

use_language("en")


def box(lines, color=INK, size=26, width=None, weight="BOLD"):
    words = VGroup(*[label(s, size=size, color=color, weight=weight) for s in lines]).arrange(DOWN, buff=0.1)
    frame = RoundedRectangle(corner_radius=0.2, width=width or words.width + 0.5, height=words.height + 0.45,
                             color=color, stroke_width=2.5).move_to(words)
    return VGroup(frame, words)


def card(k, head, sub, x):
    frame = RoundedRectangle(corner_radius=0.25, width=4.25, height=3.6, color=GUIDE, stroke_width=2.5).move_to(at(x, 0.1))
    num = label(str(k), size=40, color=EFFECT, weight="BOLD").move_to(frame.get_top() + DOWN * 0.55)
    heading = VGroup(*[label(s, size=22, weight="BOLD") for s in head]).arrange(DOWN, buff=0.1).next_to(num, DOWN, buff=0.3)
    detail = VGroup(*[label(s, size=20, color=MUTED) for s in sub]).arrange(DOWN, buff=0.08).next_to(heading, DOWN, buff=0.3)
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
        step = VGroup(label("4", size=30, color=EFFECT, weight="BOLD"), label("Estimate the effect", size=34, weight="BOLD")).arrange(RIGHT, buff=0.3)
        step.move_to(at(0, 2.6))
        result = label("+29%p", size=72, color=EFFECT, weight="BOLD").move_to(at(0, 0.4))
        tick = VGroup(icon("check", INK, height=0.36, stroke=4), label("After the balance check", size=26, weight="BOLD")).arrange(RIGHT, buff=0.15)
        stamp = VGroup(RoundedRectangle(corner_radius=0.2, width=tick.width + 0.5, height=tick.height + 0.3, color=INK, stroke_width=2.5).move_to(tick), tick)
        stamp.next_to(result, DOWN, buff=0.35)
        self.add(step, result, stamp)

        # Beat 1: the story so far.
        title = label("The story so far", size=36, weight="BOLD").move_to(at(0, 3.0))
        with self.clock.beat():
            self.play(FadeOut(VGroup(step, result, stamp)), FadeIn(title, shift=DOWN * 0.1), run_time=0.9)

        # Beats 2-4: a timeline from -10%p to +29%p.
        xs = (-5.0, -1.7, 1.7, 5.0)
        nodes = VGroup(
            box(["Simple", "comparison"], MUTED),
            box(["Different", "starting lines"], INK),
            box(["Pair by", "propensity score"], INK),
            box(["Compare", "again"], EFFECT),
        )
        for n, x in zip(nodes, xs):
            n.move_to(at(x, 0.9))
        arrows = VGroup(*[Arrow(nodes[k].get_right(), nodes[k + 1].get_left(), color=GUIDE, stroke_width=4, buff=0.15)
                          for k in range(3)])
        naive = label("−10%p", size=40, color=MUTED, weight="BOLD").next_to(nodes[0], DOWN, buff=0.35)
        naive_note = label("Training looks useless", size=22, color=MUTED).next_to(naive, DOWN, buff=0.12)
        why = label("Higher BMI → more sign-ups", size=22, color=MUTED).next_to(nodes[1], DOWN, buff=0.35)
        matched = label("+29%p", size=40, color=EFFECT, weight="BOLD").next_to(nodes[3], DOWN, buff=0.35)
        with self.clock.beat():
            t = self.now()
            self.until(t, 0.3)
            self.play(FadeIn(nodes[0], shift=UP * 0.1), run_time=0.6)
            self.until(t, 2.4)
            self.play(FadeIn(naive, shift=UP * 0.1), FadeIn(naive_note), run_time=0.7)
        with self.clock.beat():
            t = self.now()
            self.play(GrowArrow(arrows[0]), FadeIn(nodes[1], shift=RIGHT * 0.1), run_time=0.8)
            self.until(t, 1.9)
            self.play(FadeIn(why, shift=UP * 0.1), run_time=0.6)
        with self.clock.beat():
            t = self.now()
            self.play(GrowArrow(arrows[1]), FadeIn(nodes[2], shift=RIGHT * 0.1), run_time=0.8)
            self.until(t, 4.05)
            self.play(GrowArrow(arrows[2]), FadeIn(nodes[3], shift=RIGHT * 0.1), run_time=0.8)
            self.until(t, 6.5)
            self.play(FadeIn(matched, scale=1.2), run_time=0.7)

        # Beat 5: same data, opposite conclusions depending on who is compared.
        with self.clock.beat():
            t = self.now()
            moral = label("Same data, opposite conclusions, depending on who we compare", size=28, color=EFFECT, weight="BOLD").move_to(at(0, -2.1))
            self.play(Indicate(naive, color=INK), Indicate(matched, color=EFFECT), run_time=1.0)
            self.until(t, 1.5)
            self.play(FadeIn(moral, shift=UP * 0.1), run_time=0.7)

        story = VGroup(title, nodes, arrows, naive, naive_note, why, matched, moral)

        # Beat 6: three things to remember.
        remember = label("Three things to remember", size=36, weight="BOLD").move_to(at(0, 3.0))
        with self.clock.beat():
            self.play(FadeOut(story), FadeIn(remember, shift=DOWN * 0.1), run_time=0.8)

        # Beats 7-9: one card per point; the detail follows its second sentence.
        cards = VGroup(
            card(1, ["Different starting lines", "can mislead a comparison"], ["The propensity score rolls", "many characteristics into one"], -4.6),
            card(2, ["Keep the outcome hidden", "until balance is checked"], ["Stops us picking a method", "to fit the answer we want"], 0.0),
            card(3, ["Say whom the", "answer is about"], ["Report how many matched", "and who was left out"], 4.6),
        )
        for c, (head_cue, detail_cue) in zip(cards, ((1.3, 6.05), (1.3, 5.6), (1.15, 5.95))):
            with self.clock.beat():
                t = self.now()
                self.play(FadeIn(c[0]), FadeIn(c[1], scale=1.2), run_time=0.6)
                self.until(t, head_cue)
                self.play(FadeIn(c[2], shift=UP * 0.1), run_time=0.6)
                self.until(t, detail_cue)
                self.play(FadeIn(c[3], shift=UP * 0.1), run_time=0.6)

        # Beat 10: the premise again; PSM only balances what was recorded.
        premise = badge("Condition").move_to(at(0, 2.9))
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(remember, cards)), FadeIn(premise, shift=DOWN * 0.1), run_time=0.8)
            self.until(t, 2.85)
            only = label("PSM can only line up recorded characteristics", size=30, weight="BOLD").next_to(premise, DOWN, buff=0.35)
            self.play(FadeIn(only, shift=DOWN * 0.1), run_time=0.7)

        # Beat 11: an unrecorded condition, like the will to lose weight, can still split the groups.
        will = box(["Will to lose weight"], MUTED, size=26, weight="NORMAL")
        will = VGroup(DashedVMobject(will[0], num_dashes=34), will[1]).move_to(at(0, 0.55))
        unrecorded = label("Not recorded", size=20, color=MUTED).next_to(will, UP, buff=0.1)
        pt_node = box(["Signs up"], PT).move_to(at(-3.6, -1.0))
        loss = box(["Weight loss"], INK).move_to(at(3.6, -1.0))
        both = VGroup(
            Arrow(will.get_corner(DOWN + LEFT), pt_node.get_top(), color=MUTED, stroke_width=4, buff=0.12),
            Arrow(will.get_corner(DOWN + RIGHT), loss.get_top(), color=MUTED, stroke_width=4, buff=0.12),
        )
        with self.clock.beat():
            t = self.now()
            self.until(t, 2.35)
            self.play(FadeIn(will), FadeIn(unrecorded), run_time=0.8)
            self.until(t, 5.4)
            self.play(FadeIn(pt_node), FadeIn(loss), LaggedStart(GrowArrow(both[0]), GrowArrow(both[1]), lag_ratio=0.3), run_time=1.2)
            self.until(t, 8.4)
            still = label("Same propensity score, yet starting lines can still differ", size=26, color=EFFECT).move_to(at(0, -2.2))
            self.play(FadeIn(still, shift=UP * 0.1), run_time=0.7)

        # Beat 12: always ask whether every important condition was recorded.
        with self.clock.beat():
            t = self.now()
            ask = VGroup(icon("clipboard-text", EFFECT, height=0.55),
                         label("Was every key characteristic that affects the outcome recorded?", size=28, color=EFFECT, weight="BOLD")).arrange(RIGHT, buff=0.2)
            ask.move_to(at(0, -2.2))
            self.until(t, 0.3)
            self.play(FadeOut(still), FadeIn(ask, shift=UP * 0.1), run_time=0.8)

        # Beat 13: not a full substitute for an experiment, but a good starting point.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(premise, only, will, unrecorded, pt_node, loss, both, ask)), run_time=0.7)
            not_rct = VGroup(label("PSM", size=40, weight="BOLD"), label("≠", size=40, color=MUTED),
                             VGroup(icon("dice", INK, height=0.55), label("Randomized experiment", size=34, weight="BOLD")).arrange(RIGHT, buff=0.15))
            not_rct.arrange(RIGHT, buff=0.35).move_to(at(0, 1.2))
            self.play(FadeIn(not_rct, shift=DOWN * 0.1), run_time=0.7)
            self.until(t, 3.55)
            start = label("But when experiments are hard, a good start toward a fair comparison", size=28, color=EFFECT, weight="BOLD").move_to(at(0, -0.4))
            self.play(FadeIn(start, shift=UP * 0.1), run_time=0.8)

        # Beat 14: one more thought; PSM drops whoever has no partner.
        row = VGroup(*[
            (hollow(member(b, PT), PT) if i in UNMATCHED_PT else member(b, PT)).move_to(at(-4.05 + 0.9 * i, 0.3))
            for i, b in enumerate(PT_BMI)
        ])
        alone = VGroup(*[row[i] for i in UNMATCHED_PT])
        row_name = label("Training", size=30, color=PT, weight="BOLD").move_to(at(-5.75, 0.3))
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(not_rct, start)), run_time=0.6)
            self.play(FadeIn(row_name), LaggedStart(*[FadeIn(m, scale=0.7) for m in row], lag_ratio=0.05), run_time=1.0)
            self.until(t, 2.35)
            dropped = label("3 dropped from the analysis", size=24, color=MUTED).next_to(alone, DOWN, buff=0.3)
            self.play(alone.animate.set_opacity(0.2), FadeIn(dropped, shift=UP * 0.1), run_time=0.8)

        # Beat 15: could we keep everyone and still level the starting line?
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(dropped), alone.animate.set_opacity(1), run_time=0.8)
            self.until(t, 0.85)
            question = label("Can we line up starting lines without dropping anyone?", size=32, color=EFFECT, weight="BOLD").move_to(at(0, 2.6))
            self.play(FadeIn(question, shift=DOWN * 0.1), run_time=0.8)

        # Beat 16: next time, weights instead of pairs; inverse probability weighting.
        with self.clock.beat():
            t = self.now()
            self.until(t, 5.7)
            sizes = (1.0, 0.85, 1.15, 0.9, 1.25, 0.8, 1.1, 1.35, 1.2, 1.45)
            filled = VGroup(*[member(b, PT).move_to(m) for b, m in zip(PT_BMI, row)])
            weight_note = label("Size = weight", size=24, color=MUTED).next_to(row, DOWN, buff=0.55)
            self.play(*[m.animate.become(f.scale(s)) for m, f, s in zip(row, filled, sizes)], FadeIn(weight_note), run_time=1.4)
            self.until(t, 8.6)
            next_tag = label("Next video", size=26, color=MUTED).move_to(at(0, -1.45))
            ipw = label("Inverse Probability Weighting (IPW)", size=44, color=EFFECT, weight="BOLD").next_to(next_tag, DOWN, buff=0.2)
            self.play(FadeOut(question), FadeIn(next_tag), Write(ipw), run_time=1.4)
