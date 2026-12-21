"""Scene 03: the four PSM steps, matching the 20 members, and the reversed result.

Beats follow narration/03_matching.txt (15 paragraphs). until() offsets are
seconds into the beat, measured from pauses in the English narration. The matching
transition (beats 8-11) is the approved silent prototype in tools/.

Outcome rule from book/PSM: a PT member reaches BMI < 25 below 26.6 and a
non-member below 26.3, so matched PT 5/7 and matched non-members 3/7.
"""

from manim import (
    Circle, Create, CurvedArrow, DashedVMobject, DOWN, FadeIn, FadeOut, Indicate, LaggedStart, LEFT, Line,
    ReplacementTransform, RIGHT, RoundedRectangle, SurroundingRectangle, Transform, UP, VGroup, Write,
)

from videos.psm.shared.common import (
    CONTROL, CONTROL_BMI, EFFECT, INK, MUTED, PAIRS, PT, PT_BMI, PsmScene, UNMATCHED_CONTROL, UNMATCHED_PT,
    at, bmi_axis, bmi_layout, hollow, icon, label, member, ps_axis, ps_layout, row_labels,
)
from videos.psm.shared.common import RoundedRectangle  # card-style boxes; overrides manim's
from videos.psm.shared.common import use_language

use_language("en")


PT_GOAL_BELOW, CONTROL_GOAL_BELOW = 26.6, 26.3
STEPS = (
    "Estimate propensity scores",
    "Pair each trainee with the closest non-trainee",
    "Check balance",
    "Compare goal rates",
)


def step_line(k, text):
    num = label(str(k), size=30, color=EFFECT, weight="BOLD")
    words = label(text, size=30)
    return VGroup(num, words).arrange(RIGHT, buff=0.35)


def ring(target, color=EFFECT, radius=0.33):
    return Circle(radius=radius, color=color, stroke_width=4).move_to(target)


class Matching(PsmScene):
    script = "03_matching"
    preview_durations = (10.6, 5.6, 7.1, 9.4, 4.4, 5.8, 14.0, 12.1, 6.1, 18.1, 9.6, 14.1, 12.4, 9.2, 4.9)
    tail = 1.0

    def animate_explanation(self):
        # The frame scene 02 ends on.
        old_axis, names = bmi_axis(), row_labels()
        pt_bmi_pos, ctrl_bmi_pos = bmi_layout()
        pt_ps_pos, ctrl_ps_pos = ps_layout()
        pts = VGroup(*[member(b, PT).move_to(p) for b, p in zip(PT_BMI, pt_bmi_pos)])
        ctrls = VGroup(*[member(b, CONTROL).move_to(p) for b, p in zip(CONTROL_BMI, ctrl_bmi_pos)])
        world = VGroup(old_axis, names, pts, ctrls)
        self.add(world)

        # Beat 1: the name of the method and its four steps.
        lines = VGroup(*[step_line(k + 1, s) for k, s in enumerate(STEPS)]).arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        lines.move_to(at(0.2, 0.1))
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(world), run_time=0.6)
            title = label("Propensity Score Matching (PSM)", size=40, weight="BOLD").move_to(at(0, 2.85))
            self.play(Write(title), run_time=1.2)
            self.until(t, 7.9)
            four = label("Four steps", size=26, color=MUTED).next_to(title, DOWN, buff=0.2)
            self.play(FadeIn(four, shift=UP * 0.1), run_time=0.6)

        # Beats 2-5: one step per beat, each after its ordinal word.
        for k, cue in enumerate((0.75, 1.35, 1.2, 1.3)):
            with self.clock.beat():
                t = self.now()
                self.until(t, cue)
                self.play(FadeIn(lines[k], shift=RIGHT * 0.15), run_time=0.6)
                if k == 2:
                    # "If not, go back to step one."
                    self.until(t, 7.35)
                    back = CurvedArrow(lines[2].get_left() + LEFT * 0.25, lines[0].get_left() + LEFT * 0.25,
                                       color=MUTED, stroke_width=4, angle=-2.4)
                    retry = label("If not", size=22, color=MUTED).next_to(back, LEFT, buff=0.15)
                    self.play(Create(back), FadeIn(retry), run_time=0.8)

        # Beat 6: the rule, no looking at outcomes until step 3 is done.
        with self.clock.beat():
            t = self.now()
            self.until(t, 2.3)
            cover = DashedVMobject(RoundedRectangle(corner_radius=0.2, width=lines.width + 0.7,
                                                    height=lines[0:3].height + 0.45, color=EFFECT, stroke_width=3),
                                   num_dashes=60).move_to(lines[0:3])
            blind = VGroup(icon("eye-off", EFFECT, height=0.5), label("Outcome hidden", size=24, color=EFFECT, weight="BOLD"))
            blind.arrange(RIGHT, buff=0.15).next_to(cover, RIGHT, buff=0.25)
            if blind.get_right()[0] > 6.9:
                blind.next_to(cover, UP, buff=0.12).align_to(cover, RIGHT)
            self.play(Create(cover), FadeIn(blind), run_time=0.9)

        # Beat 7: why, then the clinical-trial analogy.
        with self.clock.beat():
            t = self.now()
            why = label("Changing the method while watching → picking the answer you want", size=26, color=MUTED).move_to(at(0, -2.3))
            self.until(t, 0.2)
            self.play(FadeIn(why, shift=UP * 0.1), run_time=0.7)
            self.until(t, 10.05)
            trial = label("Clinical trials don't reassign after seeing results", size=26, color=MUTED).move_to(why)
            self.play(FadeOut(why, shift=UP * 0.1), FadeIn(trial, shift=UP * 0.1), run_time=0.7)

        # Beat 8: back to the 20 members; equal starting BMI means equal score, so they move to the score axis.
        new_axis = ps_axis()
        blind_badge = VGroup(icon("eye-off", MUTED, height=0.4), label("Outcome hidden", size=22, color=MUTED)).arrange(RIGHT, buff=0.12)
        blind_badge.move_to(at(5.6, 3.4))
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(title, four, lines, back, retry, cover, trial)),
                      ReplacementTransform(blind, blind_badge), run_time=0.8)
            self.play(FadeIn(world), run_time=0.8)
            self.until(t, 7.0)
            ghosts = VGroup(*[m.copy().set_opacity(0.18) for m in [*pts, *ctrls]])
            self.add(ghosts)
            self.play(
                ReplacementTransform(old_axis[0], new_axis[0]),
                FadeOut(old_axis[1:], shift=UP * 0.1), FadeIn(new_axis[1:], shift=UP * 0.1),
                *[m.animate.move_to(p) for m, p in zip(pts, pt_ps_pos)],
                *[m.animate.move_to(p) for m, p in zip(ctrls, ctrl_ps_pos)],
                run_time=2.2,
            )
            self.play(FadeOut(ghosts), run_time=0.7)

        # Beat 9: join equal scores; seven pairs.
        with self.clock.beat():
            t = self.now()
            links = VGroup()
            for i, j in PAIRS:
                links.add(Line(pts[i].get_center(), ctrls[j].get_center(), color=INK, stroke_width=3).set_z_index(-1))
            self.play(LaggedStart(*[Create(l) for l in links], lag_ratio=0.45), run_time=2.6)
            self.until(t, 3.0)
            seven = label("7 pairs", size=34, color=INK, weight="BOLD").move_to(at(0, 3.35))
            self.play(FadeIn(seven, scale=1.2), run_time=0.5)

        # Beat 10: members without a partner turn hollow; leftover non-members are fine.
        with self.clock.beat():
            t = self.now()
            legend = label("Hollow circle = no partner", size=22, color=MUTED).move_to(at(-1.2, 3.35))
            self.until(t, 2.7)
            self.play(
                *[Transform(ctrls[j], hollow(ctrls[j], CONTROL)) for j in UNMATCHED_CONTROL],
                *[Transform(pts[i], hollow(pts[i], PT)) for i in UNMATCHED_PT],
                seven.animate.move_to(at(-5.2, 3.35)), FadeIn(legend), run_time=1.2,
            )
            self.until(t, 7.6)
            self.play(Indicate(names[0], color=EFFECT, scale_factor=1.1), run_time=1.0)
            self.until(t, 10.3)
            okay = label("Leftover non-trainees are fine", size=24, color=CONTROL).next_to(names[1], DOWN, buff=0.2).align_to(names[1], LEFT)
            self.play(FadeIn(okay, shift=UP * 0.1), Indicate(VGroup(*[ctrls[j] for j in UNMATCHED_CONTROL]), color=CONTROL),
                      run_time=1.0)

        # Beat 11: the matched groups have the same mean starting BMI.
        matched = VGroup(*[pts[i] for i, _ in PAIRS], *[ctrls[j] for _, j in PAIRS])
        unmatched = VGroup(*[pts[i] for i in UNMATCHED_PT], *[ctrls[j] for j in UNMATCHED_CONTROL])
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(okay), unmatched.animate.set_opacity(0.35), run_time=0.6)
            pt_mean = label("Matched 7: mean 26.3", size=21, color=PT).next_to(names[0], DOWN, buff=0.16).align_to(names[0], LEFT)
            ctrl_mean = label("Matched 7: mean 26.3", size=21, color=CONTROL).next_to(names[1], DOWN, buff=0.16).align_to(names[1], LEFT)
            self.until(t, 2.8)
            self.play(FadeIn(pt_mean, shift=DOWN * 0.1), FadeIn(ctrl_mean, shift=DOWN * 0.1), run_time=0.8)
            self.until(t, 5.8)
            level = label("Starting lines lined up", size=30, color=EFFECT, weight="BOLD").move_to(at(1.6, 3.35))
            self.play(FadeOut(legend), FadeIn(level, shift=DOWN * 0.1), run_time=0.7)

        # Beat 12: only now open the outcomes; yellow rings mark who reached the goal.
        pt_hit = [i for i, _ in PAIRS if PT_BMI[i] < PT_GOAL_BELOW]
        ctrl_hit = [j for _, j in PAIRS if CONTROL_BMI[j] < CONTROL_GOAL_BELOW]
        with self.clock.beat():
            t = self.now()
            reached = VGroup(ring(at(4.35, 3.4), radius=0.14), label("Reached goal", size=22, color=EFFECT)).arrange(RIGHT, buff=0.12)
            reached.move_to(at(5.6, 3.4))
            self.play(FadeOut(level), ReplacementTransform(blind_badge, reached), run_time=0.8)
            self.until(t, 2.75)
            pt_rings = VGroup(*[ring(pts[i]) for i in pt_hit])
            pt_rate = label("5 of 7 = 71%", size=26, color=PT, weight="BOLD").next_to(pt_mean, DOWN, buff=0.14).align_to(pt_mean, LEFT)
            self.play(LaggedStart(*[Create(r) for r in pt_rings], lag_ratio=0.2), run_time=1.2)
            self.play(FadeIn(pt_rate, shift=DOWN * 0.1), run_time=0.6)
            self.until(t, 7.36)
            ctrl_rings = VGroup(*[ring(ctrls[j]) for j in ctrl_hit])
            ctrl_rate = label("3 of 7 = 43%", size=26, color=CONTROL, weight="BOLD").next_to(ctrl_mean, DOWN, buff=0.14).align_to(ctrl_mean, LEFT)
            self.play(LaggedStart(*[Create(r) for r in ctrl_rings], lag_ratio=0.2), run_time=0.9)
            self.play(FadeIn(ctrl_rate, shift=DOWN * 0.1), run_time=0.6)

        # Beat 13: +29 points after matching against -10 points before; the direction flips.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(reached), run_time=0.5)
            self.until(t, 2.45)
            after = label("+29%p", size=44, color=EFFECT, weight="BOLD").move_to(at(2.4, 3.3))
            self.play(FadeIn(after, scale=1.3), run_time=0.7)
            self.until(t, 5.45)
            before = VGroup(label("Simple comparison", size=22, color=MUTED), label("−10%p", size=34, color=MUTED, weight="BOLD")).arrange(RIGHT, buff=0.15)
            arrow = label("→", size=36, color=MUTED)
            VGroup(before, arrow).arrange(RIGHT, buff=0.3).next_to(after, LEFT, buff=0.3)
            self.play(FadeIn(before, shift=RIGHT * 0.1), FadeIn(arrow), run_time=0.7)
            self.until(t, 8.6)
            flipped = label("Conclusion flipped", size=24, color=EFFECT).next_to(after, RIGHT, buff=0.3)
            self.play(FadeIn(flipped), Indicate(after, color=EFFECT, scale_factor=1.15), run_time=0.9)

        # Beat 14: but look again; three PT members found no partner.
        with self.clock.beat():
            t = self.now()
            self.until(t, 0.3)
            self.play(FadeOut(VGroup(pt_rings, ctrl_rings, before, arrow, after, flipped)), run_time=0.8)
            self.until(t, 3.6)
            alone = VGroup(*[pts[i] for i in UNMATCHED_PT])
            self.play(alone.animate.set_opacity(1), run_time=0.5)
            # One outline around the three: their circles nearly touch, so separate rings would overlap.
            alone_box = SurroundingRectangle(alone, color=EFFECT, buff=0.14, corner_radius=0.2, stroke_width=4)
            self.play(Create(alone_box), run_time=0.9)

        # Beat 15: why were they left out, and what does that do to the result? Scene 04 opens here.
        with self.clock.beat():
            ask = label("Why were they left out, and how does it affect the result?", size=30, color=EFFECT, weight="BOLD").move_to(at(0.6, 3.35))
            self.play(FadeOut(seven), FadeIn(ask, shift=DOWN * 0.1), run_time=0.8)
