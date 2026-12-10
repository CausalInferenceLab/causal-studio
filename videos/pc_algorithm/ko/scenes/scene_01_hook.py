from pathlib import Path

import numpy as np
from manim import *

from videos.pc_algorithm.shared.common import (
    FONT,
    FONT_WEIGHT,
    GRAY_DARK,
    GRAY_MID,
    NODE_COLOR,
    NODE_NAME,
    NODE_RADIUS,
    POS,
    WHITE,
    YELLOW_MAIN,
    Narration,
    caption,
    make_arrow,
    make_graph,
    node_point,
    set_conditioned,
)


AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "01_hook.timings.json"
TRUE_EDGES = [("C", "T"), ("C", "D"), ("T", "V"), ("D", "V"), ("V", "Y")]
KEYS = ["C", "T", "D", "V", "Y"]


def sample_rows(k=5):
    """First rows of the notebook data (02_pc_algorithm_ko cell 7, seed 0)."""
    rng = np.random.default_rng(0)
    n = 5000
    C = rng.binomial(1, 1 / 6, size=n)
    T = 2 * C + rng.normal(size=n)
    D = 5 * C + rng.normal(size=n)
    V = 0.7 * T + 0.7 * D + rng.normal(size=n)
    Y = 0.9 * V + rng.normal(size=n)
    # First rows plus the first year-end row, so both values of C show up.
    idx = list(range(k - 1)) + [int(np.argmax(C == 1))]
    return [(int(C[i]), T[i], D[i], V[i], Y[i]) for i in idx]


def data_table():
    header = [Text(NODE_NAME[k], font=FONT, weight=FONT_WEIGHT, font_size=24, color=NODE_COLOR[k]) for k in KEYS]
    cells = header[:]
    for row in sample_rows():
        cells.append(Text(str(row[0]), font=FONT, weight=FONT_WEIGHT, font_size=24, color=WHITE))
        cells += [Text(f"{v:.1f}", font=FONT, weight=FONT_WEIGHT, font_size=24, color=WHITE) for v in row[1:]]
    cells += [Text("⋮", font=FONT, weight=FONT_WEIGHT, font_size=24, color=GRAY_MID) for _ in KEYS]
    grid = VGroup(*cells).arrange_in_grid(rows=7, cols=5, buff=(0.7, 0.32))
    line = Line(grid.get_left(), grid.get_right(), stroke_color=GRAY_DARK, stroke_width=2)
    line.next_to(VGroup(*header), DOWN, buff=0.16).set_x(grid.get_x())
    return VGroup(grid, line)


def small_graph(scale=0.4):
    """The lesson's five-node graph in miniature, colors matching the full graph."""
    pts = {k: np.array([x * scale, y * scale, 0]) for k, (x, y) in POS.items()}
    dots = VGroup(*[
        Circle(radius=0.15, color=NODE_COLOR[k], stroke_width=3).set_fill(BLACK, 1).move_to(pts[k])
        for k in KEYS
    ])
    arrows = VGroup(*[
        Arrow(pts[a], pts[b], buff=0.17, stroke_width=3, tip_length=0.13, max_tip_length_to_length_ratio=0.3)
        for a, b in TRUE_EDGES
    ])
    return VGroup(arrows, dots).move_to(ORIGIN)


def small_table(height=1.45):
    return data_table().scale_to_fit_height(height)


class Scene01Hook(Scene):
    """
    Scene 01: hook (그래프는 누가 그려 줬을까?)
    스크립트: videos/pc_algorithm/ko/narration/01_hook.txt
    참조 ipynb: book/causal_discovery/02_pc_algorithm_ko.ipynb 들어가며 (cells 1-3), 데이터 cell 7

    Beats: 1 인과 그래프 / 2 그래프 → 효과 / 3 누가 그렸나 / 4 두 갈래 → PC 알고리즘
           5 쇼핑몰 변수 다섯과 진짜 관계 / 6 데이터만 보고 찾기
    """

    def construct(self):
        nar = Narration(self, AUDIO)
        center = DOWN * 0.1
        nodes, names = make_graph(KEYS, center)
        arrows = {e: make_arrow(*e, center=center) for e in TRUE_EDGES}

        # ── Beat 1: 인과 그래프 ───────────────────────────
        graph = VGroup(*arrows.values(), *nodes.values())
        self.play(FadeIn(graph, scale=0.95), run_time=1.2)
        nar.at(1, "무엇이 무엇의")
        label = caption("인과 그래프", 32).to_edge(UP, buff=0.5)
        self.play(FadeIn(label, shift=DOWN * 0.2), run_time=0.6)

        # ── Beat 2: 그래프 → 통제할 변수, 효과 ────────────
        nar.at(2, "어떤 변수를 통제할지")
        ctrl = caption("통제", 24, YELLOW_MAIN).next_to(nodes["C"], RIGHT, buff=0.25)
        self.play(*set_conditioned(nodes["C"], True), FadeIn(ctrl), run_time=0.8)
        # Only 광고 and 매출 get names, and only when the narration names them.
        nar.at(2, "광고가 매출을", lead=0.2)
        names["T"].set_color(YELLOW_MAIN)
        names["Y"].set_color(YELLOW_MAIN)
        path = VGroup(arrows[("T", "V")], arrows[("V", "Y")])
        effect = caption("광고 → 매출, 효과는 얼마?", 34, YELLOW_MAIN).move_to(label)
        self.play(
            path.animate.set_color(YELLOW_MAIN),
            FadeIn(names["T"], shift=RIGHT * 0.15),
            FadeIn(names["Y"], shift=UP * 0.15),
            Transform(label, effect),
            run_time=0.8,
        )
        graph.add(names["T"], names["Y"])

        # ── Beat 3: 그 그래프는 누가? ─────────────────────
        nar.at(3)
        self.play(
            *set_conditioned(nodes["C"], False),
            FadeOut(ctrl),
            graph.animate.set_opacity(0.25),
            Transform(label, caption("이 그래프는 누가 그렸을까?", 38).move_to(label)),
            run_time=0.9,
        )

        # ── Beat 4: 인과추론의 두 갈래 → PC 알고리즘 ──────
        # Two columns that mirror each other: left takes a graph (+ data) and
        # returns a number; right takes data and returns the graph.
        nar.at(4)
        self.play(FadeOut(graph), FadeOut(label), run_time=0.5)
        root = caption("인과추론", 40).move_to(UP * 3.1)
        self.play(FadeIn(root, shift=DOWN * 0.2), run_time=0.6)

        lx, rx = -3.5, 3.5
        left_title = caption("인과효과 추정", 32, WHITE).move_to([lx, 1.85, 0])
        right_title = caption("인과구조 발견", 32, YELLOW_MAIN).move_to([rx, 1.85, 0])
        branch_l = Line(root.get_bottom() + DOWN * 0.1, left_title.get_top() + UP * 0.1, stroke_width=3, color=GRAY_MID)
        branch_r = Line(root.get_bottom() + DOWN * 0.1, right_title.get_top() + UP * 0.1, stroke_width=3, color=GRAY_MID)
        nar.at(4, "인과효과를 추정하는")
        self.play(Create(branch_l), FadeIn(left_title), run_time=0.6)
        nar.at(4, "인과구조를 발견하는", lead=-0.4)
        self.play(Create(branch_r), FadeIn(right_title), run_time=0.6)

        # Left column: graph + data → effect size.
        left_ex = caption("성향점수 · RDD", 22, GRAY_MID).next_to(left_title, DOWN, buff=0.15)
        given = small_graph()
        plus = caption("+", 32, GRAY_MID)
        table_l = small_table()
        left_in = VGroup(given, plus, table_l).arrange(RIGHT, buff=0.35).move_to([lx, 0.2, 0])
        given_tag = caption("이미 아는 그래프", 20, GRAY_MID).next_to(given, DOWN, buff=0.15)
        down_l = Arrow(UP * 0.25, DOWN * 0.25, buff=0, stroke_width=5, color=GRAY_MID).move_to([lx, -1.05, 0])
        effect = caption("광고 → 매출 효과 = 0.63", 30, WHITE).move_to([lx, -1.9, 0])
        nar.at(4, "먼저,", lead=-0.5)
        self.play(FadeIn(left_ex), FadeIn(left_in, shift=UP * 0.2), run_time=0.8)
        nar.at(4, "이미 안다고", lead=-1.4)
        self.play(Circumscribe(given, color=WHITE, buff=0.12), FadeIn(given_tag), run_time=1.0)
        nar.at(4, "그 위에서", lead=-1.3)
        self.play(GrowArrow(down_l), FadeIn(effect, shift=DOWN * 0.2), run_time=0.8)
        left_col = VGroup(left_title, left_ex, left_in, given_tag, down_l, effect)

        # Right column: data → graph.
        # The char-position estimate runs ~2s early in this long beat; leads below
        # are measured from pauses in 01_hook.mp3.
        table_r = small_table().move_to([rx, 0.2, 0])
        down_r = Arrow(UP * 0.25, DOWN * 0.25, buff=0, stroke_width=5, color=YELLOW_MAIN).move_to([rx, -1.05, 0])
        found = small_graph(0.36).move_to([rx, -2.25, 0])
        nar.at(4, "반대로", lead=-1.35)
        self.play(left_col.animate.set_opacity(0.4), branch_l.animate.set_opacity(0.4), FadeIn(table_r, shift=UP * 0.2), run_time=0.8)
        nar.at(4, "그래프 자체를", lead=-0.6)
        self.play(GrowArrow(down_r), FadeIn(found[1], scale=0.8), run_time=0.6)
        self.play(LaggedStart(*[GrowArrow(a) for a in found[0]], lag_ratio=0.15), run_time=0.8)

        # "PC" is its own object so it can grow into the title below.
        pc_word = caption("PC", 22, GRAY_MID)
        right_ex = VGroup(pc_word, caption("·", 22, GRAY_MID), caption("LiNGAM", 22, GRAY_MID))
        right_ex.arrange(RIGHT, buff=0.1).next_to(right_title, DOWN, buff=0.15)
        nar.at(4, "피씨 알고리즘과", lead=-0.3)
        self.play(FadeIn(right_ex), run_time=0.6)
        nar.at(4, "이번 영상에서는", lead=-0.1)
        self.play(Indicate(pc_word, color=YELLOW_MAIN, scale_factor=1.4), run_time=0.6)
        title = caption("PC 알고리즘", 56)
        self.play(
            FadeOut(VGroup(root, branch_l, branch_r, left_col, right_title, table_r, down_r, found, right_ex[1:])),
            ReplacementTransform(pc_word, title[:2]),
            run_time=0.9,
        )
        self.play(FadeIn(title[2:], shift=LEFT * 0.2), run_time=0.5)

        # ── Beat 5: 쇼핑몰, 변수 다섯, 진짜 관계 ──────────
        nar.at(5)
        shop = caption("예시: 온라인 쇼핑몰", 30, GRAY_MID).to_corner(UL, buff=0.6)
        # The first graph was dimmed in beat 3, so build fresh nodes here.
        nodes, names = make_graph(KEYS, center)
        self.play(FadeOut(title), FadeIn(shop), run_time=0.6)
        phrases = {"C": "연말 시즌", "T": "광고,", "D": "자연 수요,", "V": "사이트 방문자", "Y": "매출, 이렇게"}
        for k in KEYS:
            nar.at(5, phrases[k], lead=0.2)
            self.play(FadeIn(nodes[k], scale=0.8), FadeIn(names[k]), run_time=0.5)

        # ── Beat 5 (계속): 진짜 관계 ─────────────────────────────
        for arrow in arrows.values():
            arrow.set_color(WHITE).set_opacity(1)
        cues = [
            ([("C", "T")], "광고도 늘고"),
            ([("C", "D")], "자연 수요도 늘어납니다"),
            ([("T", "V"), ("D", "V")], "둘 다 방문자를"),
            ([("V", "Y")], "방문자가 매출을"),
        ]
        for group, phrase in cues:
            nar.at(5, phrase, lead=0.3)
            self.play(*[GrowArrow(arrows[e]) for e in group], run_time=0.6)

        # ── Beat 6: 데이터만 보고 찾기 ───────────────────
        # The answer fades to faint dashed edges with a "?" on each, so the
        # viewer sees what PC must recover; the question sits centered on top.
        nar.at(6)
        low = center + DOWN * 0.35
        ghosts = VGroup()
        marks = VGroup()
        for e, arrow in arrows.items():
            a, b = node_point(e[0], low), node_point(e[1], low)
            line = DashedLine(a, b, buff=NODE_RADIUS + 0.05, dash_length=0.12).set_stroke(GRAY_MID, 3, opacity=0.6)
            ghosts.add(line)
            marks.add(caption("?", 30, YELLOW_MAIN).move_to(line.get_center()).add_background_rectangle(BLACK, 1, buff=0.06))
        self.play(
            FadeOut(shop),
            VGroup(*nodes.values(), *names.values()).animate.shift(DOWN * 0.35),
            *[ReplacementTransform(arrows[e], g) for e, g in zip(arrows, ghosts)],
            run_time=0.9,
        )
        self.play(LaggedStart(*[FadeIn(m, scale=0.6) for m in marks], lag_ratio=0.12), run_time=0.8)
        nar.at(6, "데이터만 보고")
        question = caption("데이터만 보고 이 그래프를 찾을 수 있을까?", 36, YELLOW_MAIN).to_edge(UP, buff=0.5)
        self.play(FadeIn(question, shift=DOWN * 0.2), run_time=0.8)
        nar.finish()
