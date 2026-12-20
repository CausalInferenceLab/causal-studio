"""Scene 02: why we need a propensity score, what it means, and its one premise.

Beats follow narration/02_propensity_score.txt (12 paragraphs). Offsets passed
to until() are seconds into the beat, measured from pauses in the English narration.
The scene opens on scene 01's last frame and returns to it at the end, so
scene 03 starts from the same 20 members on the starting-BMI axis.
"""

from manim import (
    Arrow, Circle, Circumscribe, DashedVMobject, DOWN, FadeIn, FadeOut, GrowArrow, Indicate, LaggedStart, LEFT, Line,
    ReplacementTransform, RIGHT, RoundedRectangle, Transform, UP, VGroup, Write,
)

from videos.psm.shared.common import (
    avatar, recolor,
    BACKGROUND, CONTROL, EFFECT, GUIDE, INK, MUTED, PT, PsmScene, at, bmi_axis, bmi_layout, icon, label,
    member, row_labels, CONTROL_BMI, PT_BMI,
)
from videos.psm.shared.common import RoundedRectangle  # card-style boxes; overrides manim's
from videos.psm.shared.common import use_language

use_language("en")


CONDITIONS = ("Starting BMI", "Age", "Sex", "Activity level", "Diet", "Sleep")


def pill(text, color=INK, size=24, dashed=False):
    words = label(text, size=size, color=color)
    box = RoundedRectangle(corner_radius=0.22, width=words.width + 0.5, height=words.height + 0.36,
                           color=color, stroke_width=2.5).move_to(words)
    if dashed:
        box = DashedVMobject(box, num_dashes=28)
    return VGroup(box, words)


def score_box(value="0.3"):
    number = label(value, size=54, color=EFFECT, weight="BOLD")
    frame = RoundedRectangle(corner_radius=0.2, width=2.3, height=1.3, color=EFFECT, stroke_width=3).move_to(number)
    title = label("Propensity score", size=24, color=EFFECT).next_to(frame, UP, buff=0.15)
    return VGroup(frame, number, title)


def people(n, cols, x0, y0, step=1.0, color=GUIDE, height=0.75):
    crowd = VGroup()
    for k in range(n):
        r, c = divmod(k, cols)
        crowd.add(avatar(color, height=height).move_to(at(x0 + c * step, y0 - r * 1.05)))
    return crowd


def frame_at(box, x, y):
    """Place a score box so its frame (not frame plus title) is centred on (x, y)."""
    return box.shift(at(x, y) - box[0].get_center())


class PropensityScore(PsmScene):
    script = "02_propensity_score"
    preview_durations = (14.5, 17.6, 7.2, 4.6, 8.9, 12.6, 5.8, 14.6, 8.7, 10.7, 11.8, 7.4)
    tail = 1.0

    def animate_explanation(self):
        # The frame scene 01 ends on.
        axis, names = bmi_axis(), row_labels()
        pt_pos, ctrl_pos = bmi_layout()
        pts = VGroup(*[member(b, PT).move_to(p) for b, p in zip(PT_BMI, pt_pos)])
        ctrls = VGroup(*[member(b, CONTROL).move_to(p) for b, p in zip(CONTROL_BMI, ctrl_pos)])
        ask = label("How do we line them up?", size=32, color=EFFECT, weight="BOLD").move_to(at(0, 3.35))
        world = VGroup(axis, names, pts, ctrls)
        self.add(world, ask)

        # Beat 1: compare only people with the same condition, 26.5 with 26.5.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(ask), run_time=0.5)
            same_pt, same_ctrl = pts[3], ctrls[6]
            others = VGroup(*[m for m in [*pts, *ctrls] if m not in (same_pt, same_ctrl)])
            self.until(t, 5.25)
            ring_pt = Circle(radius=0.36, color=EFFECT, stroke_width=4).move_to(same_pt)
            self.play(others.animate.set_opacity(0.3), Write(ring_pt), run_time=0.8)
            self.until(t, 8.45)
            ring_ctrl = Circle(radius=0.36, color=EFFECT, stroke_width=4).move_to(same_ctrl)
            pair = Line(same_pt.get_center(), same_ctrl.get_center(), color=EFFECT, stroke_width=4).set_z_index(-1)
            same = label("Compare like with like", size=30, color=EFFECT, weight="BOLD").move_to(at(0, 3.35))
            self.play(Write(ring_ctrl), Write(pair), FadeIn(same, shift=DOWN * 0.1), run_time=1.0)

        # Beat 2: but there are many conditions, so an exact twin is nearly impossible.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(world, ring_pt, ring_ctrl, pair, same)), run_time=0.6)
            others.set_opacity(1)
            person = VGroup(avatar(PT, height=1.7), label("Trainee", size=26, color=PT, weight="BOLD"))
            person.arrange(DOWN, buff=0.25).move_to(at(-4.7, 0.5))
            self.play(FadeIn(person, shift=UP * 0.15), run_time=0.6)
            tags = VGroup(*[pill(text) for text in CONDITIONS])
            for k, tag in enumerate(tags):
                r, c = divmod(k, 3)
                tag.move_to(at(-1.7 + c * 2.65, 1.1 - r * 1.2))
            for tag, cue in zip(tags, (3.9, 5.6, 6.8, 7.85, 9.55, 10.4)):
                self.until(t, cue)
                self.play(FadeIn(tag, shift=LEFT * 0.15), run_time=0.45)
            self.until(t, 13.35)
            twin = label("A partner who matches on all of these → almost impossible", size=30, color=EFFECT, weight="BOLD").move_to(at(0, -2.0))
            self.play(FadeIn(twin, shift=UP * 0.1), run_time=0.7)

        # Beat 3: the propensity score sums the conditions up in one number.
        score = frame_at(score_box(), 3.4, 0.8)
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(twin), run_time=0.5)
            self.until(t, 3.25)
            arrow = Arrow(at(person.get_right()[0], 0.8), score[0].get_left(), color=GUIDE, stroke_width=5, buff=0.3)
            self.play(ReplacementTransform(tags, score[1]), FadeIn(score[0]), FadeIn(score[2]), run_time=1.6)
            self.play(GrowArrow(arrow), run_time=0.5)

        # Beat 4: definition.
        with self.clock.beat():
            meaning = VGroup(
                label("Propensity score =", size=30, color=EFFECT, weight="BOLD"),
                label("the probability of signing up, given these characteristics", size=28),
            ).arrange(DOWN, buff=0.15).move_to(at(0, -2.0))
            self.play(FadeIn(meaning, shift=UP * 0.1), run_time=0.8)

        # Beat 5: 0.3 means about 3 out of 10 such members sign up.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(person, arrow, meaning)), score.animate.scale(0.8).move_to(at(0, 2.45)), run_time=0.8)
            self.until(t, 4.2)
            crowd = people(10, 10, -4.5, 0.2)
            self.play(LaggedStart(*[FadeIn(p, scale=0.7) for p in crowd], lag_ratio=0.06), run_time=1.0)
            self.until(t, 6.4)
            chosen = (1, 5, 8)
            share = label("About 3 in 10 sign up", size=28, color=MUTED).move_to(at(0, -1.25))
            self.play(*[Transform(crowd[k], recolor(crowd[k], PT)) for k in chosen], FadeIn(share, shift=UP * 0.1), run_time=0.8)

        # Beat 6: the score is estimated from the records with logistic regression.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(crowd, share)), ReplacementTransform(score, score := frame_at(score_box(), 4.4, 0.3)), run_time=0.8)
            records = VGroup(icon("clipboard-text", INK, height=1.1), label("Member records", size=26)).arrange(DOWN, buff=0.2)
            records.move_to(at(-4.6, 0.3))
            model_name = label("Statistical model", size=28, weight="BOLD")
            model = VGroup(RoundedRectangle(corner_radius=0.2, width=3.9, height=1.3, color=INK, stroke_width=3), model_name)
            model.move_to(at(0, 0.3))
            flow = VGroup(
                Arrow(records.get_right(), model.get_left(), color=GUIDE, stroke_width=5, buff=0.25),
                Arrow(model.get_right(), score[0].get_left(), color=GUIDE, stroke_width=5, buff=0.25),
            )
            self.play(FadeIn(records), run_time=0.6)
            self.play(GrowArrow(flow[0]), FadeIn(model), run_time=0.8)
            self.play(GrowArrow(flow[1]), run_time=0.6)
            self.until(t, 8.4)
            logistic = label("Logistic regression", size=28, weight="BOLD").move_to(model_name)
            hint = label("Predicts the chance of a yes / no event", size=24, color=MUTED).next_to(model, DOWN, buff=0.3)
            self.play(ReplacementTransform(model_name, logistic), FadeIn(hint, shift=UP * 0.1), run_time=0.8)

        # Beat 7: two people, A and B, both with score 0.3.
        cards = VGroup()
        for name, x in (("A", -3.3), ("B", 3.3)):
            head = VGroup(label(name, size=40, weight="BOLD"), avatar(MUTED, height=1.1)).arrange(RIGHT, buff=0.3)
            tag = pill("Propensity score 0.3", EFFECT, size=26).next_to(head, DOWN, buff=0.3)
            cards.add(VGroup(head, tag).move_to(at(x, 1.55)))
        with self.clock.beat():
            self.play(FadeOut(VGroup(records, flow, model, logistic, hint, score)), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cards], lag_ratio=0.3), run_time=1.2)

        # Beat 8: different conditions, the same 30% chance of signing up.
        with self.clock.beat():
            t = self.now()
            traits = VGroup()
            for card, lines in zip(cards, (("Slightly higher BMI", "Younger"), ("Slightly lower BMI", "Older"))):
                traits.add(VGroup(*[label(s, size=26, color=MUTED) for s in lines]).arrange(DOWN, buff=0.15).next_to(card, DOWN, buff=0.35))
            self.until(t, 0.3)
            self.play(FadeIn(traits[0], shift=UP * 0.1), run_time=0.7)
            self.until(t, 4.05)
            self.play(FadeIn(traits[1], shift=UP * 0.1), run_time=0.7)
            self.until(t, 8.15)
            differ = label("≠", size=56, color=MUTED).move_to(at(0, traits[0].get_center()[1]))
            self.play(FadeIn(differ), run_time=0.5)
            self.until(t, 10.2)
            same_chance = label("Both: a 30% chance of signing up", size=30, color=EFFECT, weight="BOLD").move_to(at(0, -2.2))
            equal = label("=", size=56, color=EFFECT).move_to(at(0, cards[0][1].get_center()[1]))
            self.play(Indicate(cards[0][1], color=EFFECT), Indicate(cards[1][1], color=EFFECT), FadeIn(equal),
                      FadeIn(same_chance, shift=UP * 0.1), run_time=1.0)

        # Beat 9: among people with the same score, who signed up looks like a lottery.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(cards, traits, differ, equal, same_chance)), run_time=0.6)
            title = label("People with a propensity score of 0.3", size=30, color=EFFECT, weight="BOLD").move_to(at(0, 2.7))
            crowd = people(10, 5, -2.4, 1.2, step=1.2)
            self.play(FadeIn(title), LaggedStart(*[FadeIn(p, scale=0.7) for p in crowd], lag_ratio=0.05), run_time=1.0)
            self.until(t, 4.5)
            dice = icon("dice", INK, height=0.8).move_to(at(4.6, 0.7))
            chosen = (1, 5, 8)
            self.play(FadeIn(dice, scale=0.6, shift=UP * 0.2), run_time=0.8)
            self.play(*[Transform(crowd[k], recolor(crowd[k], PT)) for k in chosen], run_time=0.8)

        # Beat 10: the lottery splits them into two similar groups, a randomized experiment inside the records.
        with self.clock.beat():
            t = self.now()
            rest = [k for k in range(10) if k not in chosen]
            self.play(
                *[crowd[k].animate.move_to(at(-5.0 + i * 1.0, 0.7)) for i, k in enumerate(chosen)],
                *[Transform(crowd[k], recolor(crowd[k], CONTROL).move_to(at(0.4 + (i % 4) * 1.1, 1.25 - (i // 4) * 1.1))) for i, k in enumerate(rest)],
                FadeOut(dice), run_time=1.2,
            )
            similar = VGroup(label("≈", size=56, color=INK), label("Similar", size=24, color=MUTED)).arrange(DOWN, buff=0.1)
            similar.move_to(at(-1.35, 0.45))
            self.play(FadeIn(similar), run_time=0.6)
            self.until(t, 6.85)
            mimic = label("Same propensity score ≈ a randomized experiment in the records", size=30, color=EFFECT, weight="BOLD").move_to(at(0, -2.0))
            self.play(FadeIn(mimic, shift=UP * 0.1), run_time=0.8)

        # Beat 11: the premise, every condition that drove sign-up must be recorded.
        with self.clock.beat():
            t = self.now()
            self.play(FadeOut(VGroup(crowd, similar, mimic, title)), run_time=0.6)
            word = label("Condition", size=30, color=BACKGROUND, weight="BOLD")
            premise = VGroup(RoundedRectangle(corner_radius=0.2, width=word.width + 0.6, height=word.height + 0.32,
                                              color=EFFECT, stroke_width=0).set_fill(EFFECT, opacity=1).move_to(word), word)
            premise.move_to(at(0, 2.8))
            self.play(FadeIn(premise, shift=DOWN * 0.1), run_time=0.6)
            self.until(t, 2.4)
            recorded = VGroup(*[pill(text, size=22) for text in CONDITIONS]).arrange_in_grid(rows=2, cols=3, buff=(0.25, 0.3))
            frame = RoundedRectangle(corner_radius=0.25, width=recorded.width + 0.6, height=recorded.height + 0.9,
                                     color=INK, stroke_width=2.5)
            frame_title = label("Recorded characteristics", size=24, color=MUTED)
            box = VGroup(frame, recorded, frame_title)
            recorded.move_to(frame).shift(DOWN * 0.18)
            frame_title.next_to(recorded, UP, buff=0.18)
            box.move_to(at(-2.0, 0.6))
            small_score = frame_at(score_box().scale(0.8), 4.6, frame.get_center()[1])
            feeds = Arrow(frame.get_right(), small_score[0].get_left(), color=GUIDE, stroke_width=5, buff=0.2)
            self.play(FadeIn(box), run_time=0.8)
            self.play(GrowArrow(feeds), FadeIn(small_score), run_time=0.8)
            self.until(t, 7.65)
            hidden = pill("Will to lose weight", MUTED, size=24, dashed=True).move_to(at(-3.6, -1.6))
            missing = label("Not recorded → not in the score", size=26, color=EFFECT).move_to(at(1.6, -1.6))
            self.play(FadeIn(hidden, shift=UP * 0.1), run_time=0.7)
            self.play(FadeIn(missing, shift=LEFT * 0.1), run_time=0.7)

        # Beat 12: we come back to this at the end; first, back to the gym data.
        with self.clock.beat():
            t = self.now()
            later = label("We will come back to this at the end", size=28, color=MUTED).move_to(at(0, -2.3))
            self.play(Circumscribe(premise, color=EFFECT, buff=0.12), FadeIn(later, shift=UP * 0.1), run_time=0.9)
            self.until(t, 3.35)
            self.play(FadeOut(VGroup(premise, box, feeds, small_score, hidden, missing, later)), run_time=0.6)
            self.play(FadeIn(world), run_time=0.9)
