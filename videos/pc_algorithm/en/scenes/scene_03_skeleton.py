from pathlib import Path

import numpy as np
from manim import *

from videos.pc_algorithm.shared.common import (
    ALL_EDGES,
    FONT,
    FONT_WEIGHT,
    GRAY_DARK,
    GRAY_MID,
    NODE_COLOR,
    RED_MAIN,
    WHITE,
    YELLOW_MAIN,
    Narration,
    caption,
    make_edge,
    make_graph,
    set_conditioned,
    step_badge,
    step_list,
)

from videos.pc_algorithm.shared.common import use_lang

use_lang("en")

# Measured against word timings of this English take.
CUE_LEADS = {
    'At first': -0.5,
    'But if we compare': -0.2,
    'Fixing ads and natural': 0.3,
    'Fixing visitors, ads': -0.3,
    'Fixing year-end': -0.3,
    'For example, the sepset': 0.5,
    'Independence is judged': 0.9,
    "Let's start with": -0.6,
    'So we try fixing': 0.4,
    'The PC algorithm can be': -0.3,
    'We compute the probability': 0.5,
    'We say the two': -0.2,
    'When fixing some': 0.5,
    'and natural demand and sales': -0.2,
}
AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "03_skeleton.timings.json"
GRAPH_CENTER = LEFT * 3.0 + DOWN * 0.1
LEDGER_X = 3.4

# Deletion order and sepsets from the notebook (02_pc_algorithm_en, cells 14-15).
# Each entry also names the spoken phrase that triggers it.
REMOVALS = [
    ("C", "Y", ["V"], 4, "Fixing visitors, year-end"),
    ("T", "D", ["C"], 4, "Fixing year-end"),
    ("T", "Y", ["V"], 4, "Fixing visitors, ads"),
    ("D", "Y", ["V"], 4, "and natural demand and sales"),
    ("C", "V", ["T", "D"], 5, "Fixing ads and natural"),
]

def notebook_data():
    """Same simulation as the notebook: C drives both T and D, nothing else links them."""
    rng = np.random.default_rng(0)
    n = 5000
    C = rng.binomial(1, 1 / 6, size=n)
    T = 2 * C + rng.normal(size=n)
    D = 5 * C + rng.normal(size=n)
    return C, T, D


class Scene03Skeleton(Scene):
    """
    Scene 03: skeleton (네 단계 소개, 모두 잇고 하나씩 지우기)
    스크립트: videos/pc_algorithm/en/narration/03_skeleton.txt
    참조 ipynb: book/causal_discovery/02_pc_algorithm_en.ipynb §2 1~2단계 (cells 13-16)

    Beats (03_skeleton.timings.json; en splits ko beat 1 in two, so later beats shift by one):
      1 네 단계 목록 → 1, 2단계 강조 → 노드 5개, 선 10개
        → STEP 2, T–D 예시로 함께 움직임 / 연말 고정 / 독립 → p값 규칙 박스
      2 고정 0개: 모든 선 검정, 지울 선 없음 → 고정 1개
      3 C–Y, T–D, T–Y, D–Y 지움, sepset 장부 기록
      4 고정 2개: C–V 지움
      5 sepset 장부 강조, T – D 행 강조
      6 뼈대: 선 5개, 화살표 없음
    """

    def construct(self):
        nar = Narration(self, AUDIO, leads=CUE_LEADS)
        nodes, names = make_graph(NODE_COLOR, GRAPH_CENTER)
        edges = {frozenset(e): make_edge(*e, center=GRAPH_CENTER) for e in ALL_EDGES}

        # ── Beat 1: 네 단계 → 모두 잇기 ───────────────────
        steps = step_list().move_to(ORIGIN)
        title = caption("The four steps of PC", 34).next_to(steps, UP, buff=0.7)
        nar.at(1, "The PC algorithm can be")
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in steps], lag_ratio=0.25), run_time=1.6)
        nar.at(1, "Let's start with")
        box = SurroundingRectangle(VGroup(steps[0], steps[1]), color=YELLOW_MAIN, buff=0.18, corner_radius=0.1)
        self.play(steps[2:].animate.set_opacity(0.3), Create(box), run_time=0.8)

        nar.at(1, "At first")
        badge = step_badge(1)
        self.play(FadeOut(VGroup(title, steps[1:], box)), ReplacementTransform(steps[0], badge), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(nodes[k], scale=0.8) for k in nodes], lag_ratio=0.15), run_time=1.4)
        self.play(LaggedStart(*[FadeIn(names[k]) for k in names], lag_ratio=0.1), run_time=0.8)

        nar.at(1, "Connecting all five")
        self.play(
            LaggedStart(*[Create(e) for e in edges.values()], lag_ratio=0.12),
            run_time=2.5,
        )

        # ── Beat 1 (cont.): 독립의 뜻과 검정 규칙 ─────────
        nar.at(2, "Then we delete")
        self.play(Transform(badge, step_badge(2)), run_time=0.6)

        td_edge = edges[frozenset(("T", "D"))]
        slot = [LEDGER_X, 0.6, 0]

        def upper(item):
            # While the scatter plot sits below, text hangs from the top of the right half.
            return item.move_to([LEDGER_X, 0, 0]).align_to([0, 2.8, 0], UP)

        # Scatter of 광고 vs 자연 수요 under the text (same data as the notebook).
        C, T, D = notebook_data()
        axes = Axes(
            x_range=[0, 8.5, 1], y_range=[0, 11.5, 1], x_length=4.0, y_length=2.9,
            axis_config={"color": GRAY_DARK, "include_ticks": False, "tip_length": 0.18},
        ).move_to([LEDGER_X, -1.55, 0])
        xl = caption("Ads", 20, GRAY_MID).next_to(axes.x_axis.get_end(), DOWN, buff=0.15)
        yl = caption("Natural demand", 20, GRAY_MID).next_to(axes.y_axis.get_end(), RIGHT, buff=0.15)
        idx = np.random.default_rng(1).choice(len(C), 300, replace=False)
        dots = VGroup(*[Dot(axes.c2p(T[i] + 3, D[i] + 3), radius=0.028, color=WHITE, fill_opacity=0.7) for i in idx])
        slope, icpt = np.polyfit(T, D, 1)
        x0, x1 = np.percentile(T, [3, 97])
        trend = DashedLine(axes.c2p(x0 + 3, slope * x0 + icpt + 3), axes.c2p(x1 + 3, slope * x1 + icpt + 3),
                           stroke_color=WHITE, stroke_width=4, dash_length=0.12)
        plot = VGroup(axes, xl, yl, dots, trend)

        nar.at(2, "For example, on days")
        together = upper(VGroup(
            caption("Days with more ads", 26),
            caption("→ demand is high too", 26),
            caption("= move together", 24, YELLOW_MAIN),
        ).arrange(DOWN, buff=0.2))
        self.play(
            td_edge.animate.set_stroke(WHITE, width=7),
            FadeIn(together[:2], shift=UP * 0.2),
            Create(axes), FadeIn(xl), FadeIn(yl),
            run_time=0.7,
        )
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.003), run_time=1.0)
        self.play(Create(trend), run_time=0.6)
        nar.at(2, "We say the two")
        self.play(FadeIn(together[2]), run_time=0.5)

        nar.at(2, "But if we compare")
        compare = upper(VGroup(
            caption("Compare within year-end", 26),
            caption("→ the tendency disappears", 26),
        ).arrange(DOWN, buff=0.2))
        legend = VGroup(*[
            VGroup(Dot(radius=0.05, color=col), caption(txt, 16, col)).arrange(RIGHT, buff=0.1)
            for txt, col in [("Year-end", YELLOW_MAIN), ("Other days", GRAY_MID)]
        ]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        legend.move_to(axes.c2p(6.6, 3.2), aligned_edge=UL)
        group_lines = VGroup()
        for c in (0, 1):
            m = C == c
            gs, gi = np.polyfit(T[m], D[m], 1)
            g0, g1 = np.percentile(T[m], [5, 95])
            group_lines.add(Line(axes.c2p(g0 + 3, gs * g0 + gi + 3), axes.c2p(g1 + 3, gs * g1 + gi + 3),
                                 stroke_color=YELLOW_MAIN if c else WHITE, stroke_width=5))
        plot.add(legend, group_lines)
        self.play(
            FadeOut(together, shift=UP * 0.2),
            FadeIn(compare, shift=UP * 0.2),
            *set_conditioned(nodes["C"], True),
            *[d.animate.set_color(YELLOW_MAIN if C[i] == 1 else GRAY_MID) for d, i in zip(dots, idx)],
            FadeOut(trend),
            FadeIn(legend),
            run_time=0.8,
        )
        self.play(Create(group_lines), run_time=0.7)

        nar.at(2, "When fixing some")
        verdict = VGroup(
            caption("Fixing removed the tendency", 26, GRAY_MID),
            VGroup(
                caption("= independent", 30, RED_MAIN),
                caption("→ delete line", 30),
            ).arrange(RIGHT, buff=0.3),
        ).arrange(DOWN, buff=0.3)
        upper(verdict)
        self.play(
            FadeOut(compare, shift=UP * 0.2),
            FadeIn(verdict, shift=UP * 0.2),
            td_edge.animate.set_stroke(RED_MAIN, width=7),
            run_time=0.7,
        )

        nar.at(2, "Independence is judged")
        rule_box = VGroup(
            caption("Conditional independence test", 26),
            caption("p-value > 0.05  →  independent", 26, YELLOW_MAIN),
            VGroup(
                caption("p-value: chance that the leftover", 22, GRAY_MID),
                caption("correlation appears by chance", 22, GRAY_MID),
            ).arrange(DOWN, buff=0.12),
        ).arrange(DOWN, buff=0.35).move_to(slot)
        # Sit where the plot was, clear of the "Natural demand" label.
        rule_box.move_to([LEDGER_X, -1.25, 0])
        self.play(
            FadeOut(verdict, shift=UP * 0.2),
            FadeOut(plot),
            FadeIn(rule_box[:2], shift=UP * 0.2),
            td_edge.animate.set_stroke(GRAY_MID, width=4),
            *set_conditioned(nodes["C"], False),
            run_time=0.7,
        )
        nar.at(2, "We compute the probability")
        self.play(FadeIn(rule_box[2]), run_time=0.5)

        # ── Beat 2: 아무것도 고정하지 않고 검정 ───────────
        nar.at(3)
        stage = self._stage(0)
        self.play(FadeIn(stage, shift=DOWN * 0.2), FadeOut(rule_box), run_time=0.6)
        self.play(
            LaggedStart(
                *[e.animate(rate_func=there_and_back).set_stroke(WHITE, width=7) for e in edges.values()],
                lag_ratio=0.08,
            ),
            run_time=2.0,
        )
        none_tag = caption("No line to delete", 24, GRAY_MID).next_to(stage, DOWN, buff=0.3)
        self.play(FadeIn(none_tag), run_time=0.5)

        nar.at(3, "So we try fixing")
        ledger_title = caption("sepset record", 26).move_to([LEDGER_X, 1.6, 0])
        rule = Line(LEFT * 1.4, RIGHT * 1.4, stroke_color=GRAY_DARK, stroke_width=2)
        rule.next_to(ledger_title, DOWN, buff=0.15)
        self.play(
            FadeOut(none_tag),
            Transform(stage, self._stage(1)),
            FadeIn(ledger_title),
            Create(rule),
            run_time=0.8,
        )

        # ── Beat 3, 4: 하나씩 지우기 ──────────────────────
        anchor = rule
        rows = {}
        for a, b, sep, beat, phrase in REMOVALS:
            if len(sep) == 2:
                nar.at(5)
                self.play(Transform(stage, self._stage(2)), run_time=0.6)
            nar.at(beat, phrase)
            row = self._ledger_row(a, b, sep)
            row.set_y(anchor.get_bottom()[1] - 0.3 - row.height / 2)
            anchor = row
            rows[(a, b)] = row
            fast = (a, b) in {("T", "Y"), ("D", "Y")}
            self._remove_edge(edges, nodes, a, b, sep, row, fast)

        # ── Beat 5: sepset 기록 강조 ──────────────────────
        nar.at(6)
        ledger = VGroup(ledger_title, rule, *rows.values())
        frame = SurroundingRectangle(ledger, color=YELLOW_MAIN, buff=0.2, corner_radius=0.1)
        self.play(FadeOut(stage), Create(frame), run_time=0.8)
        nar.at(6, "For example, the sepset")
        td = rows[("T", "D")]
        others = [r for k, r in rows.items() if k != ("T", "D")]
        self.play(*[r.animate.set_opacity(0.3) for r in others], td.animate.scale(1.15), run_time=0.6)
        self.play(Indicate(td[2], color=WHITE, scale_factor=1.4), run_time=1.0)

        # ── Beat 6: 뼈대 ─────────────────────────────────
        nar.at(7)
        self.play(
            *[r.animate.set_opacity(1) for r in others],
            td.animate.scale(1 / 1.15),
            FadeOut(frame),
            run_time=0.8,
        )
        nar.at(7, "The remaining lines")
        self.play(*[e.animate.set_stroke(WHITE, width=5) for e in edges.values()], run_time=0.8)
        skeleton_label = VGroup(
            caption("Skeleton", 36),
            caption("No arrows yet", 24, GRAY_MID),
        ).arrange(DOWN, buff=0.25).move_to(ledger)  # takes over the sepset ledger's spot
        nar.at(7, "We call this the skeleton")
        self.play(FadeOut(ledger), FadeIn(skeleton_label[0], shift=UP * 0.2), run_time=0.7)
        nar.at(7, "we haven't drawn")
        self.play(FadeIn(skeleton_label[1]), run_time=0.5)
        nar.finish()

    # ── helpers ────────────────────────────────────────
    def _stage(self, k):
        return caption(f"Variables fixed: {k}", 28).move_to([LEDGER_X, 3.0, 0])

    def _ledger_row(self, a, b, sep):
        pair = VGroup(
            Text(a, font=FONT, weight=FONT_WEIGHT, font_size=26, color=NODE_COLOR[a]),
            Text("–", font=FONT, weight=FONT_WEIGHT, font_size=26, color=GRAY_MID),
            Text(b, font=FONT, weight=FONT_WEIGHT, font_size=26, color=NODE_COLOR[b]),
        ).arrange(RIGHT, buff=0.15)
        given = caption("given:", 22, GRAY_MID)
        sep_letters = VGroup(
            *[Text(s, font=FONT, weight=FONT_WEIGHT, font_size=26, color=NODE_COLOR[s]) for s in sep]
        ).arrange(RIGHT, buff=0.2)
        # Fixed columns so rows line up even when the sepset has two variables.
        pair.move_to([LEDGER_X - 1.0, 0, 0])
        given.move_to([LEDGER_X + 0.15, 0, 0])
        sep_letters.next_to(given, RIGHT, buff=0.3)
        return VGroup(pair, given, sep_letters)

    def _remove_edge(self, edges, nodes, a, b, sep, row, fast=False):
        k = 0.6 if fast else 1.0
        edge = edges.pop(frozenset((a, b)))

        anims = []
        for s in sep:
            anims += set_conditioned(nodes[s], True)
        self.play(*anims, edge.animate.set_stroke(WHITE, width=7), run_time=0.6 * k)
        self.wait(0.5 * k)

        dashed = DashedVMobject(edge.copy().set_stroke(RED_MAIN, width=5), num_dashes=18)
        mark = caption("independent", 22, RED_MAIN)
        mark.add_background_rectangle(color=BLACK, opacity=0.85, buff=0.08)
        mark.move_to(edge.point_from_proportion(0.5)).set_z_index(3)
        self.play(ReplacementTransform(edge, dashed), FadeIn(mark, scale=0.8), run_time=0.5 * k)
        self.wait(0.5 * k)

        anims = []
        for s in sep:
            anims += set_conditioned(nodes[s], False)
        self.play(
            FadeOut(dashed),
            FadeOut(mark),
            TransformFromCopy(VGroup(nodes[a], nodes[b]), row),
            *anims,
            run_time=0.8 * k,
        )
