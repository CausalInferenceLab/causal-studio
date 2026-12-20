"""Thumbnail for the Korean PSM video: the title and one graph that shows matching itself.

Treatment (top) and control (bottom) members sit on a propensity-score axis; each PT
member is joined to the non-member with the nearest score, and the rest fade out.

Render from the repository root:
    manim -s --resolution 1920,1080 --media_dir videos/psm/ko/build/manim videos/psm/ko/src/thumbnail.py Thumbnail
"""

from manim import Circle, DOWN, LEFT, Line, Scene, UL, VGroup

from videos.psm.shared.common import (
    BACKGROUND, CONTROL, EFFECT, GUIDE, MUTED, PT, at, backdrop, label, tint,
)

X0, X1 = 0.7, 6.3            # axis extent on screen
PT_Y, CONTROL_Y, AXIS_Y = 1.25, -0.75, -1.85
PT_SCORES = (0.32, 0.46, 0.60, 0.74, 0.90)
CONTROL_SCORES = (0.06, 0.17, 0.30, 0.44, 0.58, 0.72)
PAIRS = ((0, 2), (1, 3), (2, 4), (3, 5))   # evenly spaced, parallel links; 0.90 has no close partner


def x_of(score):
    return X0 + score * (X1 - X0)


def dot(score, y, color, faded=False):
    disc = Circle(radius=0.27).set_fill([tint(color, 0.3), color], opacity=1).set_sheen_direction(UL)
    disc.set_stroke(tint(color, 0.45), width=2.5).move_to(at(x_of(score), y))
    return disc.set_opacity(0.3) if faded else disc


class Thumbnail(Scene):
    def construct(self):
        self.camera.background_color = BACKGROUND
        self.add(backdrop())

        title = label("성향점수", size=92, weight="BOLD")
        title2 = label("매칭", size=92, weight="BOLD").next_to(title, DOWN, buff=0.25, aligned_edge=LEFT)
        english = label("Propensity Score Matching", size=30, color=MUTED).next_to(title2, DOWN, buff=0.45, aligned_edge=LEFT)
        words = VGroup(title, title2, english).move_to(at(-3.2, 0.1))

        matched_pt = {p for p, _ in PAIRS}
        matched_ctrl = {c for _, c in PAIRS}
        pts = [dot(s, PT_Y, PT, faded=i not in matched_pt) for i, s in enumerate(PT_SCORES)]
        ctrls = [dot(s, CONTROL_Y, CONTROL, faded=j not in matched_ctrl) for j, s in enumerate(CONTROL_SCORES)]
        links = VGroup(*[
            Line(pts[p].get_bottom(), ctrls[c].get_top(), color=EFFECT, stroke_width=6) for p, c in PAIRS
        ])
        axis = Line(at(X0 - 0.2, AXIS_Y), at(X1 + 0.2, AXIS_Y), color=GUIDE, stroke_width=4)
        ticks = VGroup(*[
            VGroup(Line(at(x_of(v), AXIS_Y - 0.08), at(x_of(v), AXIS_Y + 0.08), color=GUIDE, stroke_width=4),
                   label(text, size=22, color=MUTED).move_to(at(x_of(v), AXIS_Y - 0.35)))
            for v, text in ((0, "0"), (0.5, "0.5"), (1, "1"))
        ])
        axis_name = label("PS", size=26, color=MUTED).move_to(at((X0 + X1) / 2, AXIS_Y - 0.75))
        rows = VGroup(
            label("Treatment", size=28, color=PT, weight="BOLD").move_to(at((X0 + X1) / 2, PT_Y + 0.7)),
            label("Control", size=28, color=CONTROL, weight="BOLD").move_to(at((X0 + X1) / 2, CONTROL_Y - 0.62)),
        )
        self.add(links, *pts, *ctrls, axis, ticks, axis_name, rows, words)
