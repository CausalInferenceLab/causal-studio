"""Shared palette, node layout, and graph helpers for the PC algorithm scenes."""

from manim import *


FONT = "Pretendard"
FONT_WEIGHT = SEMIBOLD

WHITE = "#FFFFFF"
GRAY_MID = "#9CA3AF"
GRAY_DARK = "#374151"
RED_MAIN = "#EF4444"
YELLOW_MAIN = "#EAB308"

# Each variable keeps one color in every scene so viewers can track it.
NODE_COLOR = {
    "C": "#EAB308",
    "T": "#3B82F6",
    "D": "#22C55E",
    "V": "#A855F7",
    "Y": "#F472B6",
}
NODE_NAME = {"C": "연말", "T": "광고", "D": "자연 수요", "V": "방문자", "Y": "매출"}

# Same layout as the book figures (draw() POS in the notebooks).
POS = {"C": (0, 2.3), "T": (-1.9, 1.2), "D": (1.9, 1.2), "V": (0, 0), "Y": (0, -1.5)}
POS_MID_Y = 0.4
GRAPH_SCALE = 1.25
NODE_RADIUS = 0.36

# Where each name label sits relative to its node; chosen to avoid edges.
LABEL_DIR = {"C": UP, "T": LEFT, "D": RIGHT, "V": RIGHT, "Y": DOWN}

ALL_EDGES = [
    ("C", "T"), ("C", "D"), ("C", "V"), ("C", "Y"),
    ("T", "D"), ("T", "V"), ("T", "Y"),
    ("D", "V"), ("D", "Y"),
    ("V", "Y"),
]


def node_point(key, center=ORIGIN):
    x, y = POS[key]
    return np.array(center) + np.array([x * GRAPH_SCALE, (y - POS_MID_Y) * GRAPH_SCALE, 0.0])


def make_node(key, center=ORIGIN, color=None):
    color = color or NODE_COLOR[key]
    circle = Circle(radius=NODE_RADIUS, stroke_color=color, stroke_width=5)
    circle.set_fill(BLACK, opacity=1)
    letter = Text(key, font=FONT, weight=FONT_WEIGHT, font_size=30, color=color)
    node = VGroup(circle, letter).move_to(node_point(key, center))
    node.set_z_index(2)
    return node


def make_name(key, node):
    label = Text(NODE_NAME[key], font=FONT, weight=FONT_WEIGHT, font_size=22, color=GRAY_MID)
    label.next_to(node, LABEL_DIR[key], buff=0.15)
    return label


def make_edge(a, b, center=ORIGIN, color=GRAY_MID):
    start, end = node_point(a, center), node_point(b, center)
    if {a, b} == {"C", "Y"}:
        # A straight C-Y line would run through V, so bend it around.
        edge = ArcBetweenPoints(start, end, angle=TAU / 5)
    else:
        edge = Line(start, end)
    edge.set_stroke(color, width=4)
    return edge


def set_conditioned(node, on=True):
    """Fill a node with its own color while it is held fixed."""
    circle, letter = node
    return [
        circle.animate.set_fill(circle.get_stroke_color() if on else BLACK, opacity=1),
        letter.animate.set_color(BLACK if on else circle.get_stroke_color()),
    ]


GREEN_OK = "#22C55E"


def make_graph(keys, center=ORIGIN, with_names=True, color=None):
    """color=None keeps each variable's own color; pass one color for a plain graph."""
    nodes = {k: make_node(k, center, color) for k in keys}
    names = {k: make_name(k, nodes[k]) for k in keys} if with_names else {}
    return nodes, names


def make_arrow(a, b, center=ORIGIN, color=WHITE):
    start, end = node_point(a, center), node_point(b, center)
    arrow = Arrow(
        start, end, buff=NODE_RADIUS + 0.04, stroke_width=5,
        tip_length=0.26, max_tip_length_to_length_ratio=0.3,
        max_stroke_width_to_length_ratio=10,
    )
    arrow.set_color(color)
    return arrow


def make_free_node(key, point, radius=NODE_RADIUS, font_size=30, color=None):
    """A node placed anywhere (for small side diagrams)."""
    color = color or NODE_COLOR[key]
    circle = Circle(radius=radius, stroke_color=color, stroke_width=5)
    circle.set_fill(BLACK, opacity=1)
    letter = Text(key, font=FONT, weight=FONT_WEIGHT, font_size=font_size, color=color)
    node = VGroup(circle, letter).move_to(point)
    node.set_z_index(2)
    return node


def free_arrow(n1, n2, color=WHITE, radius=NODE_RADIUS):
    arrow = Arrow(
        n1.get_center(), n2.get_center(), buff=radius + 0.04, stroke_width=5,
        tip_length=0.22, max_tip_length_to_length_ratio=0.35,
        max_stroke_width_to_length_ratio=10,
    )
    return arrow.set_color(color)


def free_line(n1, n2, color=GRAY_MID, radius=NODE_RADIUS):
    return Line(n1.get_center(), n2.get_center(), buff=radius).set_stroke(color, width=4)


def caption(text, size=26, color=WHITE):
    return Text(text, font=FONT, weight=FONT_WEIGHT, font_size=size, color=color)


class Narration:
    """Place animations on measured narration timings.

    at(beat, phrase) waits until the moment the phrase is spoken, estimated
    from its character position inside that beat's chunk.
    """

    def __init__(self, scene, timings_path, leads=None):
        import json
        from pathlib import Path

        # Optional per-phrase leads measured from word timings (used when a call passes no lead).
        self.leads = leads or {}

        path = Path(timings_path)
        data = json.loads(path.read_text(encoding="utf-8"))
        self.scene = scene
        self.chunks = data["chunks"]
        self.total = float(data["totalDuration"])
        self.late = []

    def t(self, beat, phrase=None):
        chunk = self.chunks[beat - 1]
        start, end, text = chunk["start"], chunk["end"], chunk["text"]
        if phrase is None:
            return start
        i = text.find(phrase)
        if i < 0:
            raise ValueError(f"Phrase not in beat {beat}: {phrase}")
        return start + (end - start) * i / len(text)

    def end(self, beat):
        return self.chunks[beat - 1]["end"]

    def wait_to(self, target, label=""):
        remaining = target - self.scene.time
        if remaining > 1 / 30:
            self.scene.wait(remaining)
        elif remaining < -0.4:
            self.late.append(f"{label}: {-remaining:.2f}s late")

    def at(self, beat, phrase=None, lead=0.0):
        lead = lead or self.leads.get(phrase, 0.0)
        self.wait_to(self.t(beat, phrase) - lead, f"beat {beat} '{phrase}'")

    def finish(self, tail=1.0):
        self.wait_to(self.total + tail, "tail")
        for item in self.late:
            print("TIMING WARNING", item)


STEPS = ["모두 잇기", "조건부 독립 검정", "Collider 확인", "Meek Rule 적용"]
UI = {"given": "고정:", "ledger": "sepset 기록"}

_LANG = {
    "en": {
        "NODE_NAME": {"C": "Year-end", "T": "Ads", "D": "Natural\ndemand", "V": "Visitors", "Y": "Sales"},
        "STEPS": ["Connect all", "Conditional independence test", "Check colliders", "Apply Meek rules"],
        "UI": {"given": "given:", "ledger": "sepset record"},
    },
}


def use_lang(lang):
    """Switch shared labels in place; en scenes call this once at import (one scene per render process)."""
    table = _LANG[lang]
    NODE_NAME.update(table["NODE_NAME"])
    STEPS[:] = table["STEPS"]
    UI.update(table["UI"])


def corner_badge(tag_text, name_text, tag_color=YELLOW_MAIN, font_size=24):
    """Top-left "TAG  name" marker; the same spot is used from scene 03 on."""
    tag = Text(tag_text, font=FONT, weight=FONT_WEIGHT, font_size=font_size - 4, color=tag_color)
    name = Text(name_text, font=FONT, weight=FONT_WEIGHT, font_size=font_size, color=WHITE)
    return VGroup(tag, name).arrange(RIGHT, buff=0.25).to_corner(UL, buff=0.4)


def step_badge(n, font_size=24):
    """STEP marker, identical in scenes 04-06 so viewers can track the step."""
    return corner_badge(f"STEP {n}", STEPS[n - 1], YELLOW_MAIN, font_size)


def check_mark(color=GREEN_OK, size=0.22):
    """Drawn tick, so it doesn't depend on the font having a check glyph."""
    return VMobject(stroke_color=color, stroke_width=6).set_points_as_corners(
        [LEFT * size, DOWN * size * 0.8 + LEFT * size * 0.2, UP * size * 0.9 + RIGHT * size * 1.1]
    )


def step_list(font_size=30):
    # Numbers sit in a fixed-width column so the narrow "1" doesn't leave a wider gap.
    rows = VGroup()
    for i, s in enumerate(STEPS, start=1):
        num = Text(str(i), font=FONT, weight=FONT_WEIGHT, font_size=font_size, color=YELLOW_MAIN)
        txt = Text(s, font=FONT, weight=FONT_WEIGHT, font_size=font_size, color=WHITE)
        y = -(i - 1) * (font_size / 48 * 0.75 + 0.35)
        num.move_to([0, y, 0])
        txt.move_to([0.45, y, 0], aligned_edge=LEFT)
        rows.add(VGroup(num, txt))
    return rows


def assoc_link(n1, n2, color=YELLOW_MAIN, angle=-TAU / 8):
    """Dotted curve meaning 'these two move together'."""
    arc = ArcBetweenPoints(n1.get_center(), n2.get_center(), angle=angle)
    arc.set_stroke(color, width=4)
    dashed = DashedVMobject(arc, num_dashes=14)
    return dashed


def letters(*keys, size=26, buff=0.15, sep="–"):
    """Colored variable letters joined by a separator, e.g. T – V – D."""
    parts = []
    for i, k in enumerate(keys):
        if i:
            parts.append(Text(sep, font=FONT, weight=FONT_WEIGHT, font_size=size, color=GRAY_MID))
        parts.append(Text(k, font=FONT, weight=FONT_WEIGHT, font_size=size, color=NODE_COLOR[k]))
    return VGroup(*parts).arrange(RIGHT, buff=buff)


# Sepsets found in step 2 (02_pc_algorithm_ko cells 13-14), in deletion order.
SEPSETS = [
    ("C", "Y", ["V"]),
    ("T", "D", ["C"]),
    ("T", "Y", ["V"]),
    ("D", "Y", ["V"]),
    ("C", "V", ["T", "D"]),
]
LEDGER_X = 3.4
GRAPH_CENTER = LEFT * 3.0 + DOWN * 0.1


def ledger_row(a, b, sep, x=LEDGER_X):
    pair = letters(a, b, size=26)
    given = caption(UI["given"], 22, GRAY_MID)
    sep_letters = VGroup(
        *[Text(s, font=FONT, weight=FONT_WEIGHT, font_size=26, color=NODE_COLOR[s]) for s in sep]
    ).arrange(RIGHT, buff=0.2)
    # Fixed columns so rows line up even when the sepset has two variables.
    pair.move_to([x - 1.0, 0, 0])
    given.move_to([x + 0.15, 0, 0])
    sep_letters.next_to(given, RIGHT, buff=0.3)
    return VGroup(pair, given, sep_letters)


def ledger_panel(x=LEDGER_X, top=1.6):
    """The full sepset ledger as it stands at the end of step 2."""
    title = caption(UI["ledger"], 26).move_to([x, top, 0])
    rule = Line(LEFT * 1.4, RIGHT * 1.4, stroke_color=GRAY_DARK, stroke_width=2)
    rule.next_to(title, DOWN, buff=0.15).set_x(x)
    rows = {}
    anchor = rule
    for a, b, sep in SEPSETS:
        row = ledger_row(a, b, sep, x)
        row.set_y(anchor.get_bottom()[1] - 0.3 - row.height / 2)
        rows[(a, b)] = row
        anchor = row
    return title, rule, rows


def ghost_node(key, center=ORIGIN, color=None):
    color = color or NODE_COLOR[key]
    ring = DashedVMobject(Circle(radius=NODE_RADIUS), num_dashes=16)
    ring.set_stroke(color, width=3, opacity=0.5)
    letter = Text(key, font=FONT, weight=FONT_WEIGHT, font_size=30, color=color).set_opacity(0.4)
    node = VGroup(ring, letter).move_to(node_point(key, center))
    node.set_z_index(2)
    return node
