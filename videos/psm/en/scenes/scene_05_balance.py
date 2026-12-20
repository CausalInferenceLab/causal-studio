"""Scene 05: checking balance with the SMD before computing the effect.

Beats follow narration/05_balance.txt (9 paragraphs). until() offsets are
seconds into the beat, measured from pauses in the English narration.

Numbers from book/PSM: before matching, mean starting BMI 26.65 (PT) and
26.08 (non-PT), sample SDs 0.652 and 0.620, pooled SD 0.636, so
SMD = 0.57 / 0.636 = 0.90. After matching both means are 26.3 and SMD = 0.
"""

from manim import (
    DashedLine, DoubleArrow, DOWN, FadeIn, FadeOut, Indicate, LaggedStart, LEFT, Line, Rectangle,
    ReplacementTransform, RIGHT, RoundedRectangle, Triangle, UP, VGroup, Write,
)

from videos.psm.shared.common import (
    CONTROL, CONTROL_BMI, CONTROL_Y, EFFECT, GUIDE, INK, MUTED, PAIRS, PT, PT_BMI, PT_Y, PsmScene,
    UNMATCHED_CONTROL, UNMATCHED_PT, at, bmi_axis, bmi_layout, bmi_x, icon, label, member, row_labels,
)
from videos.psm.shared.common import RoundedRectangle  # card-style boxes; overrides manim's
from videos.psm.shared.common import use_language

use_language("en")


PT_MEAN, CTRL_MEAN, POOLED_SD, MATCHED_MEAN = 26.65, 26.08, 0.636, 26.3
GAUGE_LEFT, GAUGE_RIGHT, GAUGE_Y = -0.6, 5.6, 3.05


def gauge_x(value):
    return GAUGE_LEFT + value * (GAUGE_RIGHT - GAUGE_LEFT)


def gauge():
    """An SMD meter from 0 to 1 with the 0.1 rule marked."""
    rule = Line(at(GAUGE_LEFT, GAUGE_Y), at(GAUGE_RIGHT, GAUGE_Y), color=GUIDE, stroke_width=3)
    ticks = VGroup()
    for value in (0.0, 0.5, 1.0):
        ticks.add(VGroup(
            Line(at(gauge_x(value), GAUGE_Y - 0.08), at(gauge_x(value), GAUGE_Y + 0.08), color=GUIDE, stroke_width=3),
            label(f"{value:g}", size=18, color=MUTED).move_to(at(gauge_x(value), GAUGE_Y - 0.28)),
        ))
    limit = DashedLine(at(gauge_x(0.1), GAUGE_Y - 0.18), at(gauge_x(0.1), GAUGE_Y + 0.18), color=EFFECT, stroke_width=3)
    limit_tag = label("0.1", size=18, color=EFFECT).move_to(at(gauge_x(0.1), GAUGE_Y - 0.28))
    name = label("SMD", size=22, color=INK, weight="BOLD").next_to(rule, LEFT, buff=0.25)
    return VGroup(rule, ticks, limit, limit_tag, name)


def pointer(value, color=EFFECT):
    tip = Triangle(color=color).set_fill(color, opacity=1).set_stroke(width=0).scale(0.11).rotate(3.14159)
    tip.move_to(at(gauge_x(value), GAUGE_Y + 0.2))
    return tip


def numbered(k, text):
    return VGroup(label(str(k), size=28, color=EFFECT, weight="BOLD"), label(text, size=28)).arrange(RIGHT, buff=0.3)


class Balance(PsmScene):
    script = "05_balance"
    preview_durations = (9.4, 3.8, 13.6, 9.1, 5.9, 4.5, 7.2, 14.6, 12.9)
    tail = 1.0

    def animate_explanation(self):
        # Beat 1: before computing the effect, check each condition is now similar.
        with self.clock.beat():
            t = self.now()
            step = VGroup(label("3", size=30, color=EFFECT, weight="BOLD"), label("Check balance", size=34, weight="BOLD")).arrange(RIGHT, buff=0.3)
            step.move_to(at(0, 2.9))
            self.play(FadeIn(step, shift=DOWN * 0.1), run_time=0.7)
            self.until(t, 4.2)
            checklist = VGroup(*[
                VGroup(RoundedRectangle(corner_radius=0.06, width=0.32, height=0.32, color=MUTED, stroke_width=2.5),
                       label(text, size=26)).arrange(RIGHT, buff=0.25)
                for text in ("Starting BMI", "Age", "Sex", "Activity level")
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(at(0, 0.2))
            prompt = label("Are the matched groups really similar?", size=26, color=MUTED).move_to(at(0, -2.1))
            self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.1) for c in checklist], lag_ratio=0.2), FadeIn(prompt), run_time=1.2)

        # Beat 2: the measure is the standardized mean difference, SMD.
        with self.clock.beat():
            name = VGroup(label("SMD", size=48, color=EFFECT, weight="BOLD"), label("Standardized mean difference", size=28, color=MUTED)).arrange(DOWN, buff=0.15)
            name.move_to(at(0, 0.4))
            self.play(FadeOut(VGroup(checklist, prompt)), FadeIn(name, scale=1.1), run_time=0.8)

        # Beat 3: how many SDs apart the means are; dividing by the SD removes units.
        with self.clock.beat():
            t = self.now()
            frac = VGroup(
                label("SMD =", size=32, color=EFFECT, weight="BOLD"),
                VGroup(label("Difference in group means", size=28), Line(LEFT * 1.7, RIGHT * 1.7, color=INK, stroke_width=2.5),
                       label("Standard deviation", size=28)).arrange(DOWN, buff=0.15),
            ).arrange(RIGHT, buff=0.35).move_to(at(0, 0.3))
            self.until(t, 0.4)
            self.play(FadeOut(name), FadeIn(frac), run_time=0.9)
            self.until(t, 8.75)
            unitless = label("Units cancel → BMI and age on the same scale", size=26, color=MUTED).move_to(at(0, -1.7))
            self.play(FadeIn(unitless, shift=UP * 0.1), run_time=0.7)

        # Beat 4: before matching, starting BMI is 0.9 SDs apart.
        axis, names = bmi_axis(), row_labels()
        pt_pos, ctrl_pos = bmi_layout()
        pts = VGroup(*[member(b, PT).move_to(p) for b, p in zip(PT_BMI, pt_pos)])
        ctrls = VGroup(*[member(b, CONTROL).move_to(p) for b, p in zip(CONTROL_BMI, ctrl_pos)])
        meter = gauge()
        mid_y, sd_y = 0.62, 0.2
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(step, frac, unitless)), run_time=0.5)
            before = label("Before matching", size=26, color=MUTED, weight="BOLD").move_to(at(-5.75, 3.05))
            before.shift(RIGHT * (-6.7 - before.get_left()[0]))  # left-aligned; too wide to end at the row labels
            self.play(FadeIn(VGroup(axis, names, pts, ctrls, before)), FadeIn(meter), run_time=0.9)
            pt_line = DashedLine(at(bmi_x(PT_MEAN), PT_Y - 0.45), at(bmi_x(PT_MEAN), mid_y), color=PT, stroke_width=3)
            ctrl_line = DashedLine(at(bmi_x(CTRL_MEAN), CONTROL_Y + 0.45), at(bmi_x(CTRL_MEAN), mid_y), color=CONTROL, stroke_width=3)
            gap = DoubleArrow(at(bmi_x(CTRL_MEAN), mid_y), at(bmi_x(PT_MEAN), mid_y), color=INK, stroke_width=3, buff=0,
                              tip_length=0.16)
            gap_tag = label("Mean gap 0.57", size=20).next_to(gap, LEFT, buff=0.15)
            sd_bar = Line(at(bmi_x(CTRL_MEAN), sd_y), at(bmi_x(CTRL_MEAN + POOLED_SD), sd_y), color=MUTED, stroke_width=6)
            sd_tag = label("SD 0.64", size=20, color=MUTED).next_to(sd_bar, LEFT, buff=0.15)
            self.play(Write(pt_line), Write(ctrl_line), run_time=0.6)
            self.play(FadeIn(gap), FadeIn(gap_tag), FadeIn(sd_bar), FadeIn(sd_tag), run_time=0.8)
            self.until(t, 3.2)
            marker = pointer(0.9)
            value = label("0.9", size=24, color=EFFECT, weight="BOLD").next_to(marker, UP, buff=0.06)
            self.play(FadeIn(marker, shift=DOWN * 0.1), FadeIn(value), run_time=0.7)
            self.until(t, 5.6)
            # Right of the gap arrow, where no circle sits between the rows.
            far = label("Very different starting lines", size=24, color=EFFECT).next_to(gap, RIGHT, buff=0.45)
            self.play(FadeIn(far, shift=DOWN * 0.1), run_time=0.6)

        # Beat 5: after matching, the pairs share their starting BMI, so SMD drops to 0.
        unmatched = VGroup(*[pts[i] for i in UNMATCHED_PT], *[ctrls[j] for j in UNMATCHED_CONTROL])
        with self.clock.beat():
            t = self.now()
            after = label("After matching", size=26, color=EFFECT, weight="BOLD").move_to(before)
            after.shift(RIGHT * (-6.7 - after.get_left()[0]))
            same_x = bmi_x(MATCHED_MEAN)
            self.play(
                FadeOut(VGroup(far, gap_tag, sd_bar, sd_tag)),
                unmatched.animate.set_opacity(0.15),
                ReplacementTransform(before, after),
                run_time=0.9,
            )
            self.until(t, 4.5)
            zero = label("0", size=24, color=EFFECT, weight="BOLD").next_to(pointer(0.0), UP, buff=0.06)
            self.play(
                pt_line.animate.move_to(at(same_x, pt_line.get_center()[1])),
                ctrl_line.animate.move_to(at(same_x, ctrl_line.get_center()[1])),
                FadeOut(gap),
                marker.animate.move_to(at(gauge_x(0.0), GAUGE_Y + 0.2)),
                ReplacementTransform(value, zero),
                run_time=1.4,
            )
            both = label("Both means 26.3", size=22, color=INK).move_to(at(same_x + 1.4, mid_y))
            self.play(FadeIn(both), run_time=0.5)

        # Beat 6: below 0.1 counts as similar enough.
        with self.clock.beat():
            t = self.now()
            ok_zone = Rectangle(width=gauge_x(0.1) - GAUGE_LEFT, height=0.36, color=EFFECT, stroke_width=0)
            ok_zone.set_fill(EFFECT, opacity=0.25).move_to(at((GAUGE_LEFT + gauge_x(0.1)) / 2, GAUGE_Y))
            ok_tag = label("Below 0.1 = similar enough", size=22, color=EFFECT).move_to(at(0, GAUGE_Y + 0.38))
            ok_tag.align_to(at(gauge_x(0.1) + 0.3, 0), LEFT)
            self.until(t, 0.3)
            self.play(FadeIn(ok_zone), FadeIn(ok_tag, shift=UP * 0.1), run_time=0.8)

        # Beat 7: if some condition stays above 0.1, rebalance, still without looking at outcomes.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(axis, names, pts, ctrls, after, pt_line, ctrl_line, both, meter, marker, zero, ok_zone, ok_tag)), run_time=0.7)
            over = label("If any characteristic still has SMD above 0.1", size=32, weight="BOLD").move_to(at(0, 2.6))
            self.play(FadeIn(over, shift=DOWN * 0.1), run_time=0.6)
            self.until(t, 5.6)
            blind = VGroup(icon("eye-off", EFFECT, height=0.45), label("Fix the balance again, outcome still hidden", size=26, color=EFFECT)).arrange(RIGHT, buff=0.2)
            blind.next_to(over, DOWN, buff=0.35)
            self.play(FadeIn(blind, shift=DOWN * 0.1), run_time=0.7)

        # Beat 8: three ways to do that.
        with self.clock.beat():
            t = self.now()
            fixes = VGroup(
                numbered(1, "Improve the propensity score model"),
                numbered(2, "Match exactly on that characteristic"),
                numbered(3, "Adjust for it with regression when estimating the effect"),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(at(0, -0.45))
            for fix, cue in zip(fixes, (1.45, 4.45, 7.2)):
                self.until(t, cue)
                self.play(FadeIn(fix, shift=RIGHT * 0.15), run_time=0.6)

        # Beat 9: only after balance comes the effect; +29%p is trustworthy because of this check.
        with self.clock.beat():
            t = self.now()
            last = VGroup(label("4", size=30, color=EFFECT, weight="BOLD"), label("Estimate the effect", size=34, weight="BOLD")).arrange(RIGHT, buff=0.3)
            last.move_to(at(0, 2.6))
            self.play(FadeOut(VGroup(over, blind, fixes)), run_time=0.6)
            self.play(FadeIn(last, shift=DOWN * 0.1), run_time=0.6)
            self.until(t, 6.3)
            result = label("+29%p", size=72, color=EFFECT, weight="BOLD").move_to(at(0, 0.4))
            badge = VGroup(icon("check", INK, height=0.36, stroke=4), label("After the balance check", size=26, weight="BOLD")).arrange(RIGHT, buff=0.15)
            frame = RoundedRectangle(corner_radius=0.2, width=badge.width + 0.5, height=badge.height + 0.3, color=INK, stroke_width=2.5).move_to(badge)
            stamp = VGroup(frame, badge).next_to(result, DOWN, buff=0.35)
            self.play(FadeIn(result, scale=1.2), run_time=0.8)
            self.play(FadeIn(stamp, shift=UP * 0.1), run_time=0.6)

