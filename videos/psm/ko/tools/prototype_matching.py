"""Silent prototype of the key transition (end of scene 02 into scene 03).

The 20 members leave the starting-BMI axis for the propensity-score axis,
equal scores are joined into 7 pairs, members without a partner turn hollow,
and the two matched groups show the same mean starting BMI (26.3).

Reference: 3Blue1Brown, Bayes theorem, CorrectViewOfFarmersAndLibrarians
(_2019/bayes/part1.py) for counting a population of individual icons, and
Vectors, VectorAddition (_2016/eola/chapter1.py) for keeping the original
visible while a copy moves into a new relation.
"""

from manim import (
    Create, DOWN, LEFT, FadeIn, FadeOut, LaggedStart, Line, ReplacementTransform, Transform, UP, VGroup,
)

from videos.psm.shared.common import (
    CONTROL, CONTROL_BMI, EFFECT, INK, MUTED, PAIRS, PT, PT_BMI, PsmScene,
    UNMATCHED_CONTROL, UNMATCHED_PT, at, bmi_axis, bmi_layout, hollow, label, member,
    ps_axis, ps_layout, row_labels,
)


class MatchingPrototype(PsmScene):
    script = "prototype_matching"
    # Provisional beats: BMI layout, move to PS axis, pair up, unmatched, equal means.
    preview_durations = (4.5, 6.0, 8.0, 6.5, 6.5)
    tail = 1.0

    def animate_explanation(self):
        pt_bmi_pos, ctrl_bmi_pos = bmi_layout()
        pt_ps_pos, ctrl_ps_pos = ps_layout()
        pts = VGroup(*[member(b, PT).move_to(p) for b, p in zip(PT_BMI, pt_bmi_pos)])
        ctrls = VGroup(*[member(b, CONTROL).move_to(p) for b, p in zip(CONTROL_BMI, ctrl_bmi_pos)])
        names = row_labels()
        old_axis, new_axis = bmi_axis(), ps_axis()

        # Beat 1: the state scene 02 leaves on screen, members ordered by starting BMI.
        with self.clock.beat():
            self.play(FadeIn(old_axis), FadeIn(names), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(m, scale=0.8) for m in [*pts, *ctrls]], lag_ratio=0.05), run_time=1.6)

        # Beat 2: same people, new axis. Faint ghosts stay behind so each circle can be followed.
        with self.clock.beat() as beat:
            ghosts = VGroup(*[m.copy().set_opacity(0.18) for m in [*pts, *ctrls]])
            self.add(ghosts)
            # Swap the axis by crossfade: morphing one title into the other garbles the glyphs.
            self.play(
                ReplacementTransform(old_axis[0], new_axis[0]),
                FadeOut(old_axis[1:], shift=UP * 0.1), FadeIn(new_axis[1:], shift=UP * 0.1),
                *[m.animate.move_to(p) for m, p in zip(pts, pt_ps_pos)],
                *[m.animate.move_to(p) for m, p in zip(ctrls, ctrl_ps_pos)],
                run_time=2.2,
            )
            self.wait(beat * 0.25)
            self.play(FadeOut(ghosts), run_time=0.8)

        # Beat 3: join equal scores, one pair at a time from the left.
        with self.clock.beat():
            lines = VGroup()
            for i, j in PAIRS:
                # Lines sit behind the circles, so stacked partners share one visible stem.
                link = Line(pts[i].get_center(), ctrls[j].get_center(), color=INK, stroke_width=3)
                link.set_z_index(-1)
                lines.add(link)
            self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.45), run_time=4.2)

        # Beat 4: whoever is left without a partner becomes a hollow circle.
        with self.clock.beat() as beat:
            legend = label("속이 빈 원 = 짝을 못 찾은 사람", size=22, color=MUTED).move_to(at(4.2, 3.35))
            self.play(
                *[Transform(pts[i], hollow(pts[i], PT)) for i in UNMATCHED_PT],
                *[Transform(ctrls[j], hollow(ctrls[j], CONTROL)) for j in UNMATCHED_CONTROL],
                FadeIn(legend),
                run_time=1.2,
            )
            self.wait(beat * 0.2)
            rings = VGroup(*[pts[i][0].copy().set_fill(opacity=0).set_stroke(EFFECT, width=3).scale(1.25)
                             for i in UNMATCHED_PT])
            self.play(Create(rings), run_time=0.9)
            self.play(FadeOut(rings), run_time=0.6)

        # Beat 5: the matched groups now start from the same line.
        with self.clock.beat():
            # Each mean sits right under its row name and the matched members brighten together.
            pt_mean = label("짝지은 7명 평균 26.3", size=21, color=PT).next_to(names[0], DOWN, buff=0.16)
            ctrl_mean = label("짝지은 7명 평균 26.3", size=21, color=CONTROL).next_to(names[1], DOWN, buff=0.16)
            for mean, name in ((pt_mean, names[0]), (ctrl_mean, names[1])):
                mean.align_to(name, LEFT)
            matched = VGroup(*[pts[i] for i, _ in PAIRS], *[ctrls[j] for _, j in PAIRS])
            unmatched = VGroup(*[pts[i] for i in UNMATCHED_PT], *[ctrls[j] for j in UNMATCHED_CONTROL])
            self.play(unmatched.animate.set_opacity(0.35), run_time=0.6)
            self.play(
                FadeIn(pt_mean, shift=DOWN * 0.1), FadeIn(ctrl_mean, shift=DOWN * 0.1),
                LaggedStart(*[m.animate.scale(1.12) for m in matched], lag_ratio=0.04),
                run_time=1.0,
            )
            self.play(*[m.animate.scale(1 / 1.12) for m in matched], run_time=0.5)
