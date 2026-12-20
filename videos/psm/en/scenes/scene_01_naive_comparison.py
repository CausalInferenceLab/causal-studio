"""Scene 01: the naive comparison, its reversal by starting BMI, and the confounder.

Beats follow narration/01_naive_comparison.txt (16 paragraphs). The data rule
from book/PSM: everyone loses 1.3 BMI in three months and PT takes off 0.3
more, so a PT member reaches the goal (< 25) below 26.6 and a non-member
below 26.3. That gives 5/10 versus 6/10.
"""

import random

from manim import (
    Arrow, DOWN, DashedLine, FadeIn, FadeOut, GrowArrow, LaggedStart, LEFT, Line, RIGHT,
    RoundedRectangle, UP, VGroup, Write, Indicate,
)

from videos.psm.shared.common import (
    CONTROL, CONTROL_BMI, EFFECT, GUIDE, INK, MUTED, PT, PT_BMI, PT_Y, CONTROL_Y, PsmScene,
    at, badge, bmi_axis, bmi_layout, bmi_x, icon, label, member, row_labels,
)
from videos.psm.shared.common import RoundedRectangle  # card-style boxes; overrides manim's
from videos.psm.shared.common import use_language

use_language("en")


PT_GOAL_BELOW, CONTROL_GOAL_BELOW = 26.6, 26.3
ROW_XS = [-4.3 + 0.9 * k for k in range(10)]
COUNT_X = 5.95


def node(text, color, x, y):
    words = label(text, size=30, color=color, weight="BOLD")
    box = RoundedRectangle(corner_radius=0.18, width=words.width + 0.6, height=words.height + 0.45,
                           color=color, stroke_width=3).move_to(words)
    return VGroup(box, words).move_to(at(x, y))


def link(start, end, color=GUIDE):
    # Points on the box edges, so the shaft never runs under a label.
    return Arrow(start, end, color=color, stroke_width=5, buff=0.12, max_tip_length_to_length_ratio=0.1)


class NaiveComparison(PsmScene):
    script = "01_naive_comparison"
    preview_durations = (4.2, 8.6, 15.9, 11.1, 7.4, 2.7, 17.6, 5.8, 6.0, 4.1, 2.7, 11.7, 8.4, 8.9, 7.7, 2.9)
    tail = 1.0

    def animate_explanation(self):
        pts = VGroup(*[member(b, PT) for b in PT_BMI])
        ctrls = VGroup(*[member(b, CONTROL) for b in CONTROL_BMI])
        # Before sorting, members sit in a mixed order and their BMI is hidden.
        rng = random.Random(3)
        pt_order, ctrl_order = list(range(10)), list(range(10))
        rng.shuffle(pt_order)
        rng.shuffle(ctrl_order)
        for slot, i in enumerate(pt_order):
            pts[i].move_to(at(ROW_XS[slot], PT_Y))
        for slot, j in enumerate(ctrl_order):
            ctrls[j].move_to(at(ROW_XS[slot], CONTROL_Y))
        for m in [*pts, *ctrls]:
            m[1].set_opacity(0)
        names = row_labels()

        # Beat 1: the gym and its three-month programme.
        with self.clock.beat():
            gym = VGroup(badge("barbell", PT, height=0.8), label("3-month personal training", size=36, weight="BOLD")).arrange(RIGHT, buff=0.3)
            gym.move_to(at(0, 3.2))
            self.play(FadeIn(gym, shift=DOWN * 0.15), run_time=0.8)

        # Beat 2: 20 overweight members, 10 in PT and 10 on their own.
        with self.clock.beat():
            self.play(FadeIn(names), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(m, scale=0.7) for m in pts], lag_ratio=0.08), run_time=1.4)
            self.play(LaggedStart(*[FadeIn(m, scale=0.7) for m in ctrls], lag_ratio=0.08), run_time=1.4)

        # Beat 3: the goal and what BMI means.
        with self.clock.beat() as beat:
            goal = label("Goal: BMI below 25", size=32, color=EFFECT, weight="BOLD").move_to(at(0, 3.2))
            formula = label("BMI = weight (kg) ÷ height (m)²", size=28).move_to(at(0, -2.2))
            who = label("WHO: 25 or more is overweight", size=24, color=MUTED).next_to(formula, DOWN, buff=0.2)
            self.play(FadeOut(gym, shift=UP * 0.15), FadeIn(goal, shift=UP * 0.15), run_time=0.8)
            self.wait(beat * 0.1)
            self.play(FadeIn(formula, shift=UP * 0.1), run_time=0.8)
            self.wait(beat * 0.35)
            self.play(FadeIn(who, shift=UP * 0.1), run_time=0.6)
            self.wait(beat * 0.2)
            self.play(FadeOut(formula), FadeOut(who), run_time=0.6)

        # Beat 4: three months later, who reached the goal.
        with self.clock.beat() as beat:
            pt_hit = [i for i, b in enumerate(PT_BMI) if b < PT_GOAL_BELOW]
            ctrl_hit = [j for j, b in enumerate(CONTROL_BMI) if b < CONTROL_GOAL_BELOW]
            checks = VGroup(
                *[icon("check", EFFECT, height=0.3, stroke=4).next_to(pts[i], UP, buff=0.08) for i in pt_hit],
                *[icon("check", EFFECT, height=0.3, stroke=4).next_to(ctrls[j], UP, buff=0.08) for j in ctrl_hit],
            )
            later = label("3 months later", size=26, color=MUTED).next_to(goal, DOWN, buff=0.15)
            pt_rate = label("5/10 = 50%", size=30, color=PT, weight="BOLD").move_to(at(COUNT_X, PT_Y))
            ctrl_rate = label("6/10 = 60%", size=30, color=CONTROL, weight="BOLD").move_to(at(COUNT_X, CONTROL_Y))
            # Only the discs dim: the hidden BMI numbers must stay hidden until the sort.
            missed = VGroup(*[pts[i][0] for i in range(10) if i not in pt_hit], *[ctrls[j][0] for j in range(10) if j not in ctrl_hit])
            self.play(FadeIn(later), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in checks[:5]], lag_ratio=0.12),
                      missed.animate.set_opacity(0.4), run_time=1.2)
            self.play(FadeIn(pt_rate, shift=LEFT * 0.1), run_time=0.5)
            self.wait(beat * 0.25)
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.1) for c in checks[5:]], lag_ratio=0.12), run_time=1.2)
            self.play(FadeIn(ctrl_rate, shift=LEFT * 0.1), run_time=0.5)

        # Beat 5: PT looks 10 percentage points worse.
        with self.clock.beat():
            gap = label("−10%p", size=40, color=EFFECT, weight="BOLD").move_to(at(COUNT_X, (PT_Y + CONTROL_Y) / 2))
            doubt = label("Training doesn't work?", size=30, color=EFFECT).move_to(at(0, -2.3))
            self.play(FadeIn(gap, scale=1.2), run_time=0.7)
            self.play(FadeIn(doubt, shift=UP * 0.1), run_time=0.7)

        # Beat 6: the answer lies in who signed up.
        with self.clock.beat():
            self.play(FadeOut(VGroup(checks, pt_rate, ctrl_rate, gap, doubt, later, goal)),
                      missed.animate.set_opacity(1), run_time=0.8)
            self.play(Indicate(names[0], color=EFFECT, scale_factor=1.1), run_time=0.8)

        # Beat 7: sort everyone by starting BMI; PT leans right, the means differ.
        pt_pos, ctrl_pos = bmi_layout()
        axis = bmi_axis()
        with self.clock.beat() as beat:
            self.play(FadeIn(axis), run_time=0.6)
            self.play(
                *[m.animate.move_to(p) for m, p in zip(pts, pt_pos)],
                *[m.animate.move_to(p) for m, p in zip(ctrls, ctrl_pos)],
                run_time=2.0,
            )
            self.play(*[m[1].animate.set_opacity(1) for m in [*pts, *ctrls]], run_time=0.6)
            self.wait(beat * 0.25)
            pt_mean_x, ctrl_mean_x = bmi_x(sum(PT_BMI) / 10), bmi_x(sum(CONTROL_BMI) / 10)
            pt_line = DashedLine(at(pt_mean_x, PT_Y - 0.5), at(pt_mean_x, PT_Y + 1.05), color=PT, stroke_width=4)
            ctrl_line = DashedLine(at(ctrl_mean_x, CONTROL_Y + 0.5), at(ctrl_mean_x, CONTROL_Y - 1.05), color=CONTROL, stroke_width=4)
            pt_mean = label("Mean 26.7", size=24, color=PT, weight="BOLD").next_to(pt_line, UP, buff=0.1)
            ctrl_mean = label("Mean 26.1", size=24, color=CONTROL, weight="BOLD").next_to(ctrl_line, DOWN, buff=0.08)
            ctrl_mean.shift(LEFT * 0.75)
            for line in (pt_line, ctrl_line):
                line.set_z_index(-1)
            self.play(Write(pt_line), FadeIn(pt_mean), run_time=0.8)
            self.play(Write(ctrl_line), FadeIn(ctrl_mean), run_time=0.8)
        means = VGroup(pt_line, ctrl_line, pt_mean, ctrl_mean)

        # Beat 8: the goal line; high starters have far to go.
        goal_x = bmi_x(25.0)
        with self.clock.beat():
            goal_line = DashedLine(at(goal_x, -1.75), at(goal_x, 3.05), color=EFFECT, stroke_width=3)
            goal_line.set_z_index(-2)
            goal_tag = label("Goal 25", size=24, color=EFFECT, weight="BOLD").next_to(goal_line, UP, buff=0.08)
            # The PT mean label sits where the long arrow runs; it returns in beat 11.
            self.play(Write(goal_line), FadeIn(goal_tag), FadeOut(pt_mean), run_time=0.9)

        # Beat 9: "27.7" lights up as it is named, the arrow follows "2.7".
        with self.clock.beat():
            far = pts[9]
            far_arrow = Arrow(at(bmi_x(27.7), 2.55), at(goal_x, 2.55), color=PT, stroke_width=5, buff=0.05,
                              max_tip_length_to_length_ratio=0.04)
            far_tag = label("2.7 ↓", size=26, color=PT, weight="BOLD").next_to(far_arrow, UP, buff=0.08)
            # Measured in the English narration: "27.7" at about 2.0-3.1 s, "2.7" from about 3.7 s.
            self.wait(1.9)
            self.play(Indicate(far, color=EFFECT), run_time=1.0)
            self.wait(0.8)
            self.play(GrowArrow(far_arrow), FadeIn(far_tag), run_time=1.4)

        # Beat 10: "25.3" lights up, then its short arrow for "only 0.3".
        with self.clock.beat():
            near = ctrls[1]
            near_arrow = Arrow(at(bmi_x(25.3), CONTROL_Y - 0.62), at(goal_x, CONTROL_Y - 0.62), color=CONTROL,
                               stroke_width=5, buff=0.0, max_tip_length_to_length_ratio=0.3)
            near_tag = label("0.3 ↓", size=26, color=CONTROL, weight="BOLD").next_to(near_arrow, DOWN, buff=0.08)
            # "25.3" at about 1.0-1.9 s, "only has to lose 0.3" from about 2.4 s.
            self.wait(0.8)
            self.play(Indicate(near, color=EFFECT), run_time=0.9)
            self.wait(0.7)
            self.play(GrowArrow(near_arrow), FadeIn(near_tag), run_time=0.8)
        distance = VGroup(goal_line, goal_tag, far_arrow, far_tag, near_arrow, near_tag)

        # Beat 11: the two groups started from different lines.
        with self.clock.beat():
            start = label("Different starting lines", size=32, color=EFFECT, weight="BOLD").move_to(at(-2.2, 3.35))
            self.play(FadeOut(distance), FadeIn(start), FadeIn(pt_mean), Indicate(pt_line, color=EFFECT), Indicate(ctrl_line, color=EFFECT), run_time=1.0)

        # Beat 12: a confounder affects both who gets PT and the outcome.
        world = VGroup(axis, names, pts, ctrls, means, start)
        bmi_node = node("Starting BMI", EFFECT, 0, 2.2)
        pt_node = node("Training", PT, -3.6, -0.4)
        out_node = node("Reached goal", INK, 3.6, -0.4)
        to_pt = link(bmi_node.get_corner(DOWN + LEFT), pt_node.get_top())
        to_out = link(bmi_node.get_corner(DOWN + RIGHT), out_node.get_top())
        effect = link(pt_node.get_right(), out_node.get_left(), INK)
        with self.clock.beat() as beat:
            self.play(FadeOut(world), run_time=0.7)
            self.play(FadeIn(pt_node), FadeIn(out_node), run_time=0.6)
            self.play(GrowArrow(effect), run_time=0.6)
            self.wait(beat * 0.1)
            self.play(FadeIn(bmi_node, shift=DOWN * 0.15), run_time=0.6)
            self.play(GrowArrow(to_pt), run_time=0.6)
            self.play(GrowArrow(to_out), run_time=0.6)
            self.wait(beat * 0.15)
            tag = label("Confounder", size=26, color=EFFECT).next_to(bmi_node, UP, buff=0.15)
            self.play(FadeIn(tag, shift=DOWN * 0.1), run_time=0.6)

        # Beat 13: the naive gap mixes the PT effect with the starting-line gap.
        with self.clock.beat() as beat:
            mix = VGroup(
                label("Naive gap", size=28),
                label("=", size=28, color=MUTED),
                label("Training effect", size=28, color=INK, weight="BOLD"),
                label("+", size=28, color=MUTED),
                label("Starting-line gap", size=28, color=EFFECT, weight="BOLD"),
            ).arrange(RIGHT, buff=0.25).move_to(at(0, -2.2))
            self.play(Indicate(effect, color=INK), run_time=0.8)
            self.play(Indicate(VGroup(to_pt, to_out), color=EFFECT), run_time=0.8)
            self.play(FadeIn(mix, shift=UP * 0.1), run_time=0.8)

        # Beat 14: randomization cuts the arrow from starting BMI to PT.
        with self.clock.beat() as beat:
            dice = icon("dice", INK, height=0.6)
            rct = VGroup(dice, label("Random assignment (RCT)", size=26, weight="BOLD")).arrange(RIGHT, buff=0.2)
            rct.next_to(pt_node, DOWN, buff=0.35)
            cut = VGroup(
                Line(to_pt.get_center() + 0.3 * (UP + LEFT), to_pt.get_center() + 0.3 * (DOWN + RIGHT), color=EFFECT, stroke_width=6),
                Line(to_pt.get_center() + 0.3 * (UP + RIGHT), to_pt.get_center() + 0.3 * (DOWN + LEFT), color=EFFECT, stroke_width=6),
            )
            self.play(FadeOut(mix), FadeIn(rct, shift=UP * 0.1), run_time=0.7)
            self.play(to_pt.animate.set_opacity(0.25), Write(cut), run_time=0.9)
            self.wait(beat * 0.15)
            even = label("Starting lines even out on their own", size=26, color=MUTED).move_to(at(0, -2.3))
            self.play(FadeIn(even, shift=UP * 0.1), run_time=0.6)

        # Beat 15: gym records are self-chosen, so the arrow stays and we must adjust.
        with self.clock.beat() as beat:
            records = VGroup(icon("clipboard-text", INK, height=0.6), label("Gym records: members chose for themselves", size=26, weight="BOLD")).arrange(RIGHT, buff=0.2)
            records.move_to(at(0, rct.get_center()[1]))
            self.play(FadeOut(rct), FadeOut(cut), FadeOut(even), FadeIn(records), to_pt.animate.set_opacity(1), run_time=0.9)
            self.play(Indicate(to_pt, color=EFFECT), run_time=0.8)
            ours = label("We must line up the starting points ourselves", size=28, color=EFFECT, weight="BOLD").move_to(at(0, -2.3))
            self.play(FadeIn(ours, shift=UP * 0.1), run_time=0.6)

        # Beat 16: back to the members on the BMI axis, the state scene 02 opens on.
        with self.clock.beat():
            ask = label("How do we line them up?", size=32, color=EFFECT, weight="BOLD").move_to(at(0, 3.35))
            self.play(FadeOut(VGroup(bmi_node, pt_node, out_node, to_pt, to_out, effect, tag, records, ours)), run_time=0.4)
            self.play(FadeIn(VGroup(axis, names, pts, ctrls)), FadeIn(ask, shift=DOWN * 0.1), run_time=0.75)
