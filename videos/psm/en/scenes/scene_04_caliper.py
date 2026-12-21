"""Scene 04: why three PT members have no partner, the caliper, and ATT versus ATM.

Beats follow narration/04_caliper.txt (13 paragraphs). until() offsets are
seconds into the beat, measured from pauses in the English narration.

Book data rule: everyone loses 1.3 BMI, PT takes off 0.3 more. All 10 PT
members: 5/10 reach the goal with PT, 3/10 would without, so ATT = +20%p.
The 7 matched: 5/7 against 3/7, so ATM = +29%p. The caliper width drawn here
(score +/- 0.05) is illustrative; the book's rule is 0.2 x SD of the logit.
"""

from manim import (
    Brace, Create, DashedLine, DOWN, FadeIn, FadeOut, Indicate, LaggedStart, LEFT, Line, Rectangle, RIGHT,
    RoundedRectangle, SurroundingRectangle, UP, VGroup, Write,
)

from videos.psm.shared.common import (
    AXIS_RIGHT, CONTROL, CONTROL_BMI, CONTROL_Y, EFFECT, INK, MUTED, PAIRS, PT, PT_BMI, PT_Y, PsmScene,
    UNMATCHED_CONTROL, UNMATCHED_PT, at, hollow, icon, label, member, ps_axis, ps_layout, ps_x, row_labels,
)
from videos.psm.shared.common import RoundedRectangle  # card-style boxes; overrides manim's
from videos.psm.shared.common import use_language

use_language("en")


HALF_BAND = 0.05 * (ps_x(1.0) - ps_x(0.0))   # caliper half-width on screen
ROW_Y = 0.4                                   # PT row in the ATT/ATM layout


def band(x, color=EFFECT):
    return Rectangle(width=2 * HALF_BAND, height=PT_Y - CONTROL_Y + 0.9, color=color, stroke_width=2.5) \
        .set_fill(color, opacity=0.12).move_to(at(x, (PT_Y + CONTROL_Y) / 2))


class Caliper(PsmScene):
    script = "04_caliper"
    preview_durations = (15.5, 6.4, 6.2, 8.2, 14.2, 5.3, 8.8, 7.4, 7.6, 10.1, 10.4, 15.7, 12.4)
    tail = 1.0

    def animate_explanation(self):
        # The frame scene 03 ends on.
        axis, names = ps_axis(), row_labels()
        pt_pos, ctrl_pos = ps_layout()
        pts = VGroup(*[
            (hollow(member(b, PT), PT) if i in UNMATCHED_PT else member(b, PT)).move_to(p)
            for i, (b, p) in enumerate(zip(PT_BMI, pt_pos))
        ])
        ctrls = VGroup(*[
            (hollow(member(b, CONTROL), CONTROL) if j in UNMATCHED_CONTROL else member(b, CONTROL)).move_to(p)
            for j, (b, p) in enumerate(zip(CONTROL_BMI, ctrl_pos))
        ])
        for j in UNMATCHED_CONTROL:
            ctrls[j].set_opacity(0.35)
        links = VGroup(*[Line(pts[i].get_center(), ctrls[j].get_center(), color=INK, stroke_width=3).set_z_index(-1)
                         for i, j in PAIRS])
        means = VGroup(
            label("Matched 7: mean 26.3", size=21, color=PT).next_to(names[0], DOWN, buff=0.16).align_to(names[0], LEFT),
            label("Matched 7: mean 26.3", size=21, color=CONTROL).next_to(names[1], DOWN, buff=0.16).align_to(names[1], LEFT),
        )
        rates = VGroup(
            label("5 of 7 = 71%", size=26, color=PT, weight="BOLD").next_to(means[0], DOWN, buff=0.14).align_to(means[0], LEFT),
            label("3 of 7 = 43%", size=26, color=CONTROL, weight="BOLD").next_to(means[1], DOWN, buff=0.14).align_to(means[1], LEFT),
        )
        alone = VGroup(*[pts[i] for i in UNMATCHED_PT])
        alone_box = SurroundingRectangle(alone, color=EFFECT, buff=0.14, corner_radius=0.2, stroke_width=4)
        ask = label("Why were they left out, and how does it affect the result?", size=30, color=EFFECT, weight="BOLD").move_to(at(0.6, 3.35))
        self.add(axis, names, links, pts, ctrls, means, rates, alone_box, ask)

        # Beat 1: the three are named one by one; no non-member is above 26.8.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(ask, means, rates)), run_time=0.6)
            for i, cue in zip(UNMATCHED_PT, (1.7, 3.1, 4.65)):
                self.until(t, cue)
                self.play(Indicate(pts[i], color=EFFECT, scale_factor=1.3), run_time=0.8)
            self.until(t, 7.9)
            gap_left = ctrls[9].get_right()[0] + 0.25
            empty = Rectangle(width=AXIS_RIGHT - gap_left, height=0.8, color=CONTROL, stroke_width=2.5)
            empty.set_fill(CONTROL, opacity=0.08).move_to(at((gap_left + AXIS_RIGHT) / 2, CONTROL_Y))
            nobody = label("None above 26.8", size=22, color=CONTROL).next_to(empty, DOWN, buff=0.12)
            self.play(FadeIn(empty), FadeIn(nobody, shift=UP * 0.1), run_time=0.9)

        # Beat 2: forcing them onto 26.8 would compare different starting lines again.
        with self.clock.beat():
            t = self.now()
            forced = VGroup(*[DashedLine(pts[i].get_center(), ctrls[9].get_center(), color=MUTED, stroke_width=3).set_z_index(-1)
                              for i in UNMATCHED_PT])
            self.until(t, 0.3)
            self.play(LaggedStart(*[Create(f) for f in forced], lag_ratio=0.25), run_time=1.4)
            self.until(t, 3.45)
            wrong = label("Different starting lines", size=26, color=EFFECT, weight="BOLD").move_to(at(3.0, 3.35))
            self.play(FadeIn(wrong, shift=DOWN * 0.1), forced.animate.set_color(EFFECT), run_time=0.7)
            self.play(FadeOut(forced), run_time=0.6)

        # Beat 3: fix a maximum distance in advance; its name is the caliper.
        example_x = pts[3].get_center()[0]
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(wrong, empty, nobody)), run_time=0.5)
            first = band(example_x)
            span = VGroup(
                Line(at(example_x - HALF_BAND, PT_Y + 1.25), at(example_x + HALF_BAND, PT_Y + 1.25), color=EFFECT, stroke_width=3),
            )
            span_tag = label("Maximum distance", size=24, color=EFFECT, weight="BOLD").next_to(span, UP, buff=0.1)
            self.play(FadeIn(first), Create(span), FadeIn(span_tag), run_time=1.0)
            self.until(t, 6.0)
            caliper_tag = label("Caliper", size=28, color=EFFECT, weight="BOLD").move_to(span_tag)
            self.play(FadeOut(span_tag, shift=UP * 0.1), FadeIn(caliper_tag, shift=UP * 0.1), run_time=0.6)

        # Beat 4: inside the range is a pair, outside is not.
        with self.clock.beat():
            t = self.now()
            self.until(t, 3.65)
            # Labels sit between the stacked non-members and the axis, clear of every circle.
            inside = label("In range → pair", size=22, color=EFFECT).move_to(at(example_x, -1.75))
            self.play(Indicate(ctrls[6], color=EFFECT, scale_factor=1.25), FadeIn(inside), run_time=0.9)
            self.until(t, 5.65)
            far_x = pts[7].get_center()[0]
            second = band(far_x)
            outside = label("Out of range → no pair", size=22, color=EFFECT).move_to(at(far_x + 0.6, -1.75))
            self.play(FadeIn(second), FadeIn(outside), run_time=0.9)

        # Beat 5: the usual width, 0.2 x the SD of the logit, shown briefly.
        with self.clock.beat():
            t = self.now()
            self.until(t, 1.6)
            formula = VGroup(
                label("Caliper =", size=28, color=EFFECT, weight="BOLD"),
                label("0.2 × SD( logit(propensity score) )", size=28),
            ).arrange(RIGHT, buff=0.2).move_to(at(0.6, 3.35))
            self.play(FadeOut(VGroup(span, caliper_tag)), FadeIn(formula, shift=DOWN * 0.1), run_time=0.8)
            self.until(t, 8.3)
            logit = label("Logit: rescales probabilities so the ends compare fairly", size=22, color=MUTED).next_to(formula, DOWN, buff=0.18)
            self.play(FadeIn(logit, shift=DOWN * 0.1), run_time=0.7)
            self.until(t, 13.4)
            self.play(FadeOut(VGroup(formula, logit, first, inside)), run_time=0.7)

        # Beat 6: the price; whoever has no partner drops out of the analysis.
        with self.clock.beat():
            t = self.now()
            cost = label("The price", size=30, color=EFFECT, weight="BOLD").move_to(at(-1.0, 3.35))
            self.play(FadeOut(VGroup(second, outside)), FadeIn(cost, shift=DOWN * 0.1), run_time=0.7)
            self.until(t, 2.1)
            dropped = label("Dropped out", size=24, color=EFFECT).next_to(alone_box, UP, buff=0.12)
            self.play(alone.animate.set_opacity(0.3), FadeIn(dropped, shift=DOWN * 0.1), run_time=0.8)

        # Beat 7: +29%p answers for the 7 matched, not all 10 PT members. Re-lay the PT members in one row.
        row = [at(-4.05 + 0.9 * k, ROW_Y) for k in range(10)]
        matched_pts = VGroup(*[pts[i] for i, _ in PAIRS])
        with self.clock.beat():
            t = self.now()
            self.play(
                FadeOut(VGroup(axis, names[1], links, ctrls, alone_box, dropped, cost)),
                names[0].animate.move_to(at(-5.75, ROW_Y)),
                alone.animate.set_opacity(1),
                *[m.animate.move_to(p) for m, p in zip(pts, row)],
                run_time=1.4,
            )
            answer = label("Who does +29%p answer for?", size=30, color=EFFECT, weight="BOLD").move_to(at(0, 3.35))
            self.play(FadeIn(answer, shift=DOWN * 0.1), run_time=0.6)
            # English order: "the seven matched trainees, not everyone who signed up".
            self.until(t, 2.6)
            bottom = Brace(matched_pts, DOWN, color=EFFECT, buff=0.15)
            bottom_tag = label("7 matched → +29%p", size=26, color=EFFECT, weight="BOLD").next_to(bottom, DOWN, buff=0.1)
            self.play(FadeIn(bottom), FadeIn(bottom_tag), run_time=0.8)
            self.until(t, 4.95)
            top = Brace(pts, UP, color=MUTED, buff=0.15)
            top_tag = label("All 10 trainees", size=24, color=MUTED).next_to(top, UP, buff=0.1)
            self.play(FadeIn(top), FadeIn(top_tag), run_time=0.7)

        # Beat 8: the effect for all PT members is the ATT, what we wanted to know.
        with self.clock.beat():
            t = self.now()
            att = label("ATT: effect on all trainees", size=26, color=INK, weight="BOLD").move_to(top_tag)
            self.play(FadeOut(answer), FadeOut(top_tag, shift=UP * 0.1), FadeIn(att, shift=UP * 0.1), top.animate.set_color(INK), run_time=0.8)
            self.until(t, 3.8)
            wanted = label("What we wanted to know", size=22, color=MUTED).next_to(att, UP, buff=0.12)
            self.play(FadeIn(wanted, shift=DOWN * 0.1), run_time=0.6)

        # Beat 9: the effect for the matched is the ATM, what a caliper actually answers.
        with self.clock.beat():
            t = self.now()
            atm = label("ATM: effect on the matched", size=26, color=EFFECT, weight="BOLD").move_to(bottom_tag)
            self.until(t, 0.2)
            self.play(FadeOut(bottom_tag, shift=DOWN * 0.1), FadeIn(atm, shift=DOWN * 0.1), run_time=0.8)
            self.until(t, 3.8)
            answered = label("What we actually answer with a caliper", size=22, color=MUTED).next_to(atm, DOWN, buff=0.12)
            self.play(FadeIn(answered, shift=UP * 0.1), run_time=0.6)

        # Beat 10: nothing in this data tells us PT's effect on the three highest.
        with self.clock.beat():
            t = self.now()
            unknown = VGroup(*[label("?", size=34, color=EFFECT, weight="BOLD").next_to(pts[i], DOWN, buff=0.2) for i in UNMATCHED_PT])
            self.until(t, 3.6)
            self.play(LaggedStart(*[FadeIn(q, shift=DOWN * 0.1) for q in unknown], lag_ratio=0.2), run_time=0.9)
            self.until(t, 5.5)
            no_one = label("No one to compare with", size=24, color=EFFECT).next_to(unknown, DOWN, buff=0.15)
            self.play(FadeIn(no_one, shift=UP * 0.1), run_time=0.6)

        # Beat 11: this example comes from a known rule, so the true answer can be checked.
        with self.clock.beat():
            t = self.now()
            rule = VGroup(
                label("The rule behind this example", size=24, color=MUTED),
                label("Everyone BMI −1.3,  training another −0.3", size=28, weight="BOLD"),
            ).arrange(RIGHT, buff=0.3)
            frame = RoundedRectangle(corner_radius=0.2, width=rule.width + 0.6, height=rule.height + 0.4, color=MUTED, stroke_width=2.5).move_to(rule)
            rule_box = VGroup(frame, rule).move_to(at(0, 3.2))
            self.until(t, 0.3)
            self.play(FadeOut(wanted), FadeIn(rule_box, shift=DOWN * 0.1), run_time=0.8)
            self.until(t, 9.0)
            check = label("We can check the true answer", size=22, color=MUTED).next_to(rule_box, DOWN, buff=0.1)
            self.play(FadeIn(check), run_time=0.6)

        # Beat 12: the three stay above 25 even with PT, so ATT is +20%p, below +29%p.
        with self.clock.beat():
            t = self.now()
            finals = VGroup(*[
                label(f"{PT_BMI[i] - 1.6:.1f}", size=20, color=PT).next_to(pts[i], DOWN, buff=0.2)
                for i in UNMATCHED_PT
            ])
            # Under the three new BMIs, clear of the ATM caption to the left.
            miss = label("Still above 25, even with training", size=20, color=PT).next_to(finals, DOWN, buff=0.15).shift(RIGHT * 0.5 + DOWN * 0.12)
            self.play(FadeOut(VGroup(unknown, no_one, check)), run_time=0.5)
            self.play(FadeIn(finals, shift=DOWN * 0.1), run_time=0.7)
            self.play(FadeIn(miss), run_time=0.6)
            self.until(t, 5.6)
            att_value = label("+20%p", size=30, color=INK, weight="BOLD").next_to(att, RIGHT, buff=0.3)
            self.play(FadeIn(att_value, scale=1.2), run_time=0.7)
            self.until(t, 7.05)
            compare = label("+20%p  <  +29%p", size=32, color=EFFECT, weight="BOLD").move_to(at(0, -2.2))
            self.play(FadeIn(compare, shift=UP * 0.1), run_time=0.7)

        # Beat 13: don't stretch the 7 to all 10; report who was matched and who dropped out.
        with self.clock.beat():
            t = self.now()
            stretch = label("Result for 7 ≠ result for all 10", size=28, color=EFFECT, weight="BOLD").move_to(compare)
            self.play(FadeOut(compare), FadeIn(stretch), Indicate(att_value, color=EFFECT), run_time=0.9)
            self.until(t, 4.05)
            report = VGroup(
                VGroup(icon("clipboard-text", INK, height=0.45), label("Also put in the report", size=24, weight="BOLD")).arrange(RIGHT, buff=0.15),
                label("Matched: 7 of 10", size=24),
                label("Left out: the 3 with the highest BMI", size=24),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            card = RoundedRectangle(corner_radius=0.2, width=report.width + 0.6, height=report.height + 0.4, color=INK, stroke_width=2.5).move_to(report)
            card_group = VGroup(card, report).move_to(at(0, -1.95))
            self.play(FadeOut(stretch), FadeOut(VGroup(finals, miss, answered)), FadeIn(card_group, shift=UP * 0.1), run_time=0.9)
