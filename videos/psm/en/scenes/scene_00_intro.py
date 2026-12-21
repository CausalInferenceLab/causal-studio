"""Scene 00: three everyday questions, experiment versus records, and the title.

English edition. Beats follow narration/00_intro.txt: coupon, new drug, PT, the shared question,
a randomized experiment, self-chosen records, then the lesson title.
"""

import random

from manim import (
    Arrow, DOWN, FadeIn, FadeOut, GrowArrow, LaggedStart, Line, RIGHT, Transform, UP, VGroup, Write,
)

from videos.psm.shared.common import (
    BACKGROUND, CONTROL, EFFECT, GUIDE, INK, MUTED, PT, PsmScene, at, avatar, badge, label, recolor,
)
from videos.psm.shared.common import use_language

use_language("en")


GRID = 4              # each panel shows a 4 x 4 crowd of 16 people
DOT = 0.2
PERSON = 0.5          # avatar diameter in the crowds
PILL_PINK = "#E8739A"
STEP = 0.62


def question(name, color, title, ask, x, glyph="#FFFFFF"):
    """An app-style icon tile with a short question under it, centered on column x."""
    pic = badge(name, color, height=1.5, tile=True, glyph=glyph).move_to(at(x, 1.0))
    head = label(title, size=32, weight="BOLD").move_to(at(x, -0.55))
    sub = label(ask, size=26, color=MUTED).next_to(head, DOWN, buff=0.18)
    return VGroup(pic, head, sub)


def crowd(cx, cy=0.15):
    """16 grey people on a grid; index = row * GRID + col, row 0 at the top."""
    dots = VGroup()
    for row in range(GRID):
        for col in range(GRID):
            x = cx + (col - (GRID - 1) / 2) * STEP
            y = cy + ((GRID - 1) / 2 - row) * STEP
            dots.add(avatar(GUIDE, height=PERSON).move_to(at(x, y)))
    return dots


def panel_title(name, text, cx):
    pic = badge(name, MUTED, height=0.6, glyph=BACKGROUND, glow=False)
    words = label(text, size=30, weight="BOLD")
    return VGroup(pic, words).arrange(RIGHT, buff=0.22).move_to(at(cx, 2.35))


class Intro(PsmScene):
    script = "00_intro"
    preview_durations = (2.7, 3.5, 3.0, 5.0, 4.6, 7.3, 7.9)
    tail = 1.0

    def animate_explanation(self):
        cards = [
            question("discount", EFFECT, "Discount coupon", "More sales?", -4.4, glyph=BACKGROUND),
            question("pill", PILL_PINK, "New drug", "Faster recovery?", 0.0),
            question("barbell", PT, "Personal training", "More weight loss?", 4.4),
        ]

        # Beats 1-3: one question per beat, left to right.
        for card in cards:
            with self.clock.beat():
                self.play(FadeIn(card[0], shift=UP * 0.2), run_time=0.6)
                self.play(FadeIn(card[1:], shift=UP * 0.1), run_time=0.6)

        # Beat 4: the three questions gather into one.
        with self.clock.beat():
            big = label("If we apply this, will the outcome improve?", size=40, color=EFFECT, weight="BOLD").move_to(at(0, -1.2))
            self.play(
                *[FadeOut(c[1:]) for c in cards],
                *[c[0].animate.scale(0.6).move_to(at(x, 1.9)) for c, x in zip(cards, (-4.4, 0.0, 4.4))],
                run_time=1.0,
            )
            arrows = VGroup(*[
                # Each arrow leaves the bottom of its icon and points at the question.
                Arrow(at(x, 1.4), at(x * 0.2, -0.65), color=GUIDE, stroke_width=4, buff=0.1,
                      max_tip_length_to_length_ratio=0.12)
                for x in (-4.4, 0.0, 4.4)
            ])
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.2), run_time=0.9)
            self.play(Write(big), run_time=1.2)

        # Beat 5: a randomized experiment mixes the two groups evenly.
        left_x, right_x = -3.6, 3.6
        with self.clock.beat():
            self.play(FadeOut(VGroup(*[c[0] for c in cards], arrows, big)), run_time=0.5)
            divider = Line(at(0, 2.7), at(0, -2.1), color=GUIDE, stroke_width=2)
            rand_title = panel_title("dice", "Randomized experiment", left_x)
            rand = crowd(left_x)
            self.play(FadeIn(rand_title), FadeIn(divider), LaggedStart(*[FadeIn(d, scale=0.6) for d in rand], lag_ratio=0.03), run_time=1.0)
            order = list(range(GRID * GRID))
            random.Random(7).shuffle(order)
            treated = set(order[:8])
            self.play(*[Transform(d, recolor(d, PT if i in treated else CONTROL)) for i, d in enumerate(rand)], run_time=1.0)
            rand_note = label("Split by drawing lots", size=26, color=MUTED).move_to(at(left_x, -1.75))
            legend = VGroup(
                avatar(PT, height=0.32), label("Treated", size=22, color=MUTED),
                avatar(CONTROL, height=0.32), label("Not treated", size=22, color=MUTED),
            ).arrange(RIGHT, buff=0.18)
            legend[2].shift(RIGHT * 0.4)
            legend[3].shift(RIGHT * 0.4)
            legend.move_to(at(0, -2.55))
            self.play(FadeIn(rand_note, shift=UP * 0.1), FadeIn(legend), run_time=0.5)

        # Beat 6: records, where people chose for themselves and the groups cluster.
        with self.clock.beat():
            rec_title = panel_title("clipboard-text", "Recorded data", right_x)
            rec = crowd(right_x)
            self.play(FadeIn(rec_title), LaggedStart(*[FadeIn(d, scale=0.6) for d in rec], lag_ratio=0.03), run_time=1.0)
            # The 8 people nearest the top-right corner signed up themselves.
            chose = set(sorted(range(GRID * GRID), key=lambda i: (i // GRID) - (i % GRID))[:8])
            self.play(*[Transform(d, recolor(d, PT if i in chose else CONTROL)) for i, d in enumerate(rec)], run_time=1.4)
            rec_note = label("People chose for themselves", size=26, color=MUTED).move_to(at(right_x, -1.75))
            self.play(FadeIn(rec_note, shift=UP * 0.1), run_time=0.5)

        # Beat 7: the lesson title, with matched pairs as its motif.
        with self.clock.beat():
            self.play(FadeOut(VGroup(divider, rand_title, rand, rand_note, legend, rec_title, rec, rec_note)), run_time=0.7)
            title = label("Propensity Score Matching", size=64, weight="BOLD").move_to(at(0, 1.1))
            subtitle = label("PSM", size=34, color=MUTED).next_to(title, DOWN, buff=0.35)
            pairs = VGroup()
            for k in range(4):
                x = -2.25 + k * 1.5
                top = avatar(PT, height=0.55).move_to(at(x, -0.95))
                bottom = avatar(CONTROL, height=0.55).move_to(at(x, -2.0))
                link = Line(top.get_bottom(), bottom.get_top(), color=EFFECT, stroke_width=4)
                pairs.add(VGroup(link, top, bottom))
            self.play(Write(title), run_time=1.4)
            self.play(FadeIn(subtitle, shift=UP * 0.1), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in pairs], lag_ratio=0.2), run_time=1.2)
