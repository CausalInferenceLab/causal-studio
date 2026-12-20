"""Shared style, data and layout for the PSM lesson.

The 20 members, their starting BMI and their propensity scores come from
book/PSM (figures fig1/fig2). Only starting BMI decides who signs up, so
members with the same starting BMI share a propensity score.
"""

from inspect import getfile
from pathlib import Path

from manim import (
    Circle, DOWN, LEFT, Line, ManimColor, ORIGIN, RIGHT, Rectangle, Scene, SVGMobject, Text, UL, UP, VGroup,
    WHITE, config, interpolate_color,
)
from manim import RoundedRectangle as _RoundedRectangle
from manimpango import list_fonts
from manim_timing import BeatClock


BACKGROUND = "#000000"   # plain black, no gradient
BACKDROP_TOP, BACKDROP_BOTTOM = BACKGROUND, BACKGROUND
INK = "#F3F5F9"
MUTED = "#A2ABBA"
GUIDE = "#5C6575"
PT = "#F2703F"        # training group, the book figures' orange, slightly warmed
CONTROL = "#4BA3D6"   # no-training group, the book figures' blue lifted for a dark background
EFFECT = "#FFC94D"    # highlight: warm gold instead of pure yellow
CARD_OPACITY = 0.08   # tint inside outlined boxes, so they read as cards

FONTS = set(list_fonts())
LABEL_FONT = next(
    (f for f in ("Pretendard", "Noto Sans KR", "Apple SD Gothic Neo", "Noto Sans CJK KR", "Malgun Gothic") if f in FONTS),
    "sans-serif",
)

# Starting BMI of each member (book/PSM fig1).
PT_BMI = (25.6, 25.9, 26.2, 26.5, 26.5, 26.8, 26.8, 27.1, 27.4, 27.7)
CONTROL_BMI = (25.0, 25.3, 25.6, 25.9, 26.2, 26.2, 26.5, 26.5, 26.8, 26.8)
# Propensity score for each starting BMI, read off book/PSM fig2.
PROPENSITY = {
    25.0: 0.11, 25.3: 0.16, 25.6: 0.23, 25.9: 0.33, 26.2: 0.44,
    26.5: 0.55, 26.8: 0.66, 27.1: 0.76, 27.4: 0.83, 27.7: 0.88,
}
# 1:1 matching without replacement: index pairs (PT, CONTROL).
PAIRS = ((0, 2), (1, 3), (2, 4), (3, 6), (4, 7), (5, 8), (6, 9))
UNMATCHED_PT = (7, 8, 9)
UNMATCHED_CONTROL = (0, 1, 5)

# Layout, in frame units. The lower ~15% of the frame stays free for subtitles.
AXIS_LEFT, AXIS_RIGHT = -4.5, 6.6
AXIS_Y = -2.05
PT_Y, CONTROL_Y = 1.45, -0.6
STACK = 0.62          # vertical step for members who share a value
RADIUS = 0.245
ROW_LABEL_X = -5.75
ROW_LABEL_RIGHT = -4.85   # right edge of row labels in non-Korean editions
BMI_MIN, BMI_MAX = 24.8, 27.9


# Text used by the shared helpers, per edition. An English scene calls use_language("en") at import.
STRINGS = {
    "ko": dict(bmi_axis="시작 BMI", ps_axis="성향점수 = PT에 등록할 확률", pt_row="PT 등록", control_row="PT 미등록"),
    "en": dict(bmi_axis="Starting BMI", ps_axis="Propensity score = chance of signing up", pt_row="Training", control_row="No training"),
}
LANGUAGE = ["ko"]


def use_language(code):
    LANGUAGE[0] = code


def text(key):
    return STRINGS[LANGUAGE[0]][key]


def label(text, size=28, color=INK, weight="NORMAL"):
    return Text(str(text), font=LABEL_FONT, font_size=size, color=color, weight=weight)


ICON_ROOT = Path(__file__).resolve().parents[2] / "assets" / "tabler-icons" / "icons"
ICON_DIR = ICON_ROOT / "outline"


def icon(name, color=INK, height=1.0, stroke=3.0, filled=True):
    """A Tabler icon: the solid version when one exists, otherwise the outline drawn as strokes."""
    solid = ICON_ROOT / "filled" / f"{name}.svg"
    if filled and solid.exists():
        shape = SVGMobject(str(solid)).set_height(height)
        return shape.set_fill(color, opacity=1).set_stroke(width=0)
    shape = SVGMobject(str(ICON_DIR / f"{name}.svg")).set_height(height)
    shape.set_stroke(color, width=stroke).set_fill(opacity=0)
    return shape


def badge(name, color=INK, height=1.0, tile=False, glyph=WHITE, glow=True):
    """An icon set in a shaded circle (or rounded tile) with a soft glow, app-icon style."""
    if tile:
        plate = _RoundedRectangle(corner_radius=0.26 * height, width=height, height=height)
    else:
        plate = Circle(radius=height / 2)
    plate.set_fill([tint(color, 0.28), interpolate_color(ManimColor(color), ManimColor(BACKGROUND), 0.18)], opacity=1)
    plate.set_sheen_direction(UL).set_stroke(tint(color, 0.5), width=1.6, opacity=0.9)
    sign = icon(name, glyph, height=0.56 * height, stroke=max(2.0, 4.2 * height))
    sign.move_to(plate)
    parts = []
    if glow:
        for scale in (1.34, 1.28, 1.22, 1.16, 1.11, 1.06):
            parts.append(plate.copy().scale(scale).set_stroke(width=0).set_fill(color, opacity=0.035))
    return VGroup(*parts, plate, sign)


def tint(color, amount):
    return interpolate_color(ManimColor(color), WHITE, amount)


class RoundedRectangle(_RoundedRectangle):
    """An outlined box gets a faint fill of its own colour, so it reads as a card."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if kwargs.get("fill_opacity", 0) == 0:
            self.set_fill(self.get_stroke_color(), opacity=CARD_OPACITY)


def backdrop():
    """Full-frame vertical gradient behind everything."""
    plate = Rectangle(width=config.frame_width + 0.2, height=config.frame_height + 0.2, stroke_width=0)
    plate.set_fill([BACKDROP_TOP, BACKDROP_BOTTOM], opacity=1).set_sheen_direction(DOWN)
    return plate.set_z_index(-100)


def avatar(color=GUIDE, height=0.75):
    """A person: a solid head-and-shoulders silhouette in a shaded badge."""
    return badge("user", color, height=height)


def recolor(person, color):
    """Target for Transform: the same avatar in another colour, in place."""
    return avatar(color, person[-2].height).move_to(person[-2])


def at(x, y):
    return ORIGIN + x * RIGHT + y * UP


def ps_x(score):
    return AXIS_LEFT + score * (AXIS_RIGHT - AXIS_LEFT)


def bmi_x(bmi):
    return AXIS_LEFT + (bmi - BMI_MIN) / (BMI_MAX - BMI_MIN) * (AXIS_RIGHT - AXIS_LEFT)


def member(bmi, color):
    """A member: a filled circle with the starting BMI inside."""
    disc = Circle(radius=RADIUS, color=color).set_fill([tint(color, 0.3), color], opacity=1)
    disc.set_sheen_direction(UL).set_stroke(tint(color, 0.45), width=2.2)
    number = label(f"{bmi:.1f}", size=16, color=INK, weight="BOLD").move_to(disc)
    return VGroup(disc, number)


def hollow(person, color):
    """Target state for a member without a partner: an outlined circle."""
    target = person.copy()
    target[0].set_fill(BACKGROUND, opacity=1).set_stroke(color, width=3)
    target[1].set_color(color)
    return target


def stacked_positions(values, x_of, row_y, direction):
    """Place members on a row; members sharing a value stack away from the axis area."""
    seen = {}
    points = []
    for value in values:
        level = seen.get(value, 0)
        seen[value] = level + 1
        points.append(at(x_of(value), row_y + direction * level * STACK))
    return points


def layout(x_of):
    """Positions of the PT row (stacking upward) and the control row (stacking downward)."""
    return (
        stacked_positions(PT_BMI, x_of, PT_Y, 1),
        stacked_positions(CONTROL_BMI, x_of, CONTROL_Y, -1),
    )


def bmi_layout():
    return layout(bmi_x)


def ps_layout():
    return layout(lambda bmi: ps_x(PROPENSITY[bmi]))


def axis(ticks, tick_text, title):
    rule = Line(at(AXIS_LEFT, AXIS_Y), at(AXIS_RIGHT, AXIS_Y), color=GUIDE, stroke_width=2.2)
    marks = VGroup()
    for value, text in zip(ticks, tick_text):
        x = value
        tick = Line(at(x, AXIS_Y - 0.07), at(x, AXIS_Y + 0.07), color=GUIDE, stroke_width=2.2)
        marks.add(VGroup(tick, label(text, size=20, color=MUTED).move_to(at(x, AXIS_Y - 0.3))))
    name = label(title, size=22, color=MUTED).move_to(at((AXIS_LEFT + AXIS_RIGHT) / 2, AXIS_Y - 0.66))
    return VGroup(rule, marks, name)


def bmi_axis():
    ticks = (25.0, 25.5, 26.0, 26.5, 27.0, 27.5)
    return axis([bmi_x(t) for t in ticks], [f"{t:.1f}" for t in ticks], text("bmi_axis"))


def ps_axis():
    ticks = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
    return axis([ps_x(t) for t in ticks], [f"{t:.1f}" for t in ticks], text("ps_axis"))


def row_labels():
    names = VGroup(
        label(text("pt_row"), size=30, color=PT, weight="BOLD").move_to(at(ROW_LABEL_X, PT_Y)),
        label(text("control_row"), size=30, color=CONTROL, weight="BOLD").move_to(at(ROW_LABEL_X, CONTROL_Y)),
    )
    if LANGUAGE[0] != "ko":
        # Longer words: smaller, and right-aligned so they keep clear of the first circle.
        for word in names:
            word.scale(0.85)
            word.shift(RIGHT * (ROW_LABEL_RIGHT - word.get_right()[0]))
    return names


class PsmScene(Scene):
    """Base scene: black background and narration-driven beats (BeatClock)."""

    script = ""
    preview_durations = ()
    tail = 0.6

    def construct(self):
        self.camera.background_color = BACKGROUND
        self.add(backdrop())
        edition = Path(getfile(type(self))).resolve().parents[1]
        path = edition / "build" / "audio" / f"{self.script}.timings.json"
        self.clock = BeatClock(self, path, self.preview_durations)
        self.animate_explanation()
        self.clock.finish(tail=self.tail)

    def animate_explanation(self):
        raise NotImplementedError

    def now(self):
        return self.renderer.time

    def until(self, start, offset):
        """Wait until `offset` seconds after `start` (a value of now()), to land on a spoken word."""
        remaining = start + offset - self.renderer.time
        if remaining > 1 / 60:
            self.wait(remaining)
