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


AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "03_skeleton.timings.json"
GRAPH_CENTER = LEFT * 3.0 + DOWN * 0.1
LEDGER_X = 3.4

# Deletion order and sepsets from the notebook (02_pc_algorithm_ko, cells 14-15).
# Each entry also names the spoken phrase that triggers it.
REMOVALS = [
    ("C", "Y", ["V"], 3, "연말과 매출이"),
    ("T", "D", ["C"], 3, "광고와 자연 수요가"),
    ("T", "Y", ["V"], 3, "광고와 매출도"),
    ("D", "Y", ["V"], 3, "자연 수요와 매출도"),
    ("C", "V", ["T", "D"], 4, "연말과 방문자가"),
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
    스크립트: videos/pc_algorithm/ko/narration/03_skeleton.txt
    참조 ipynb: book/causal_discovery/02_pc_algorithm_ko.ipynb §2 1~2단계 (cells 13-16)

    Beats (03_skeleton.timings.json):
      1 네 단계 목록 → 1, 2단계 강조 → 노드 5개, 선 10개
        → STEP 2, T–D 예시로 함께 움직임 / 연말 고정 / 독립 → p값 규칙 박스
      2 고정 0개: 모든 선 검정, 지울 선 없음 → 고정 1개
      3 C–Y, T–D, T–Y, D–Y 지움, sepset 장부 기록
      4 고정 2개: C–V 지움
      5 sepset 장부 강조, T – D 행 강조
      6 뼈대: 선 5개, 화살표 없음
    """

    def construct(self):
        nar = Narration(self, AUDIO)
        nodes, names = make_graph(NODE_COLOR, GRAPH_CENTER)
        edges = {frozenset(e): make_edge(*e, center=GRAPH_CENTER) for e in ALL_EDGES}

        # ── Beat 1: 네 단계 → 모두 잇기 ───────────────────
        steps = step_list().move_to(ORIGIN)
        title = caption("PC 알고리즘의 네 단계", 34).next_to(steps, UP, buff=0.7)
        nar.at(1, "피씨 알고리즘은 크게", lead=0.6)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in steps], lag_ratio=0.25), run_time=1.6)
        nar.at(1, "먼저 첫 두 단계", lead=0.9)
        box = SurroundingRectangle(VGroup(steps[0], steps[1]), color=YELLOW_MAIN, buff=0.18, corner_radius=0.1)
        self.play(steps[2:].animate.set_opacity(0.3), Create(box), run_time=0.8)

        nar.at(1, "처음에는", lead=0.3)
        badge = step_badge(1)
        self.play(FadeOut(VGroup(title, steps[1:], box)), ReplacementTransform(steps[0], badge), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(nodes[k], scale=0.8) for k in nodes], lag_ratio=0.15), run_time=1.4)
        self.play(LaggedStart(*[FadeIn(names[k]) for k in names], lag_ratio=0.1), run_time=0.8)

        nar.at(1, "다섯 변수를 모두")
        self.play(
            LaggedStart(*[Create(e) for e in edges.values()], lag_ratio=0.12),
            run_time=2.5,
        )

        # ── Beat 1 (cont.): 독립의 뜻과 검정 규칙 ─────────
        nar.at(1, "그리고 선을 하나씩")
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
        xl = caption("광고", 20, GRAY_MID).next_to(axes.x_axis.get_end(), DOWN, buff=0.15)
        yl = caption("자연 수요", 20, GRAY_MID).next_to(axes.y_axis.get_end(), RIGHT, buff=0.15)
        idx = np.random.default_rng(1).choice(len(C), 300, replace=False)
        dots = VGroup(*[Dot(axes.c2p(T[i] + 3, D[i] + 3), radius=0.028, color=WHITE, fill_opacity=0.7) for i in idx])
        slope, icpt = np.polyfit(T, D, 1)
        x0, x1 = np.percentile(T, [3, 97])
        trend = DashedLine(axes.c2p(x0 + 3, slope * x0 + icpt + 3), axes.c2p(x1 + 3, slope * x1 + icpt + 3),
                           stroke_color=WHITE, stroke_width=4, dash_length=0.12)
        plot = VGroup(axes, xl, yl, dots, trend)

        nar.at(1, "예를 들어 광고를")
        together = upper(VGroup(
            caption("광고 많은 날", 26),
            caption("→ 자연 수요도 높음", 26),
            caption("= 함께 움직임", 24, YELLOW_MAIN),
        ).arrange(DOWN, buff=0.2))
        self.play(
            td_edge.animate.set_stroke(WHITE, width=7),
            FadeIn(together[:2], shift=UP * 0.2),
            Create(axes), FadeIn(xl), FadeIn(yl),
            run_time=0.7,
        )
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.003), run_time=1.0)
        self.play(Create(trend), run_time=0.6)
        nar.at(1, "이걸 두 변수가", lead=-1.2)
        self.play(FadeIn(together[2]), run_time=0.5)

        nar.at(1, "그런데 연말인 날은", lead=-0.8)
        compare = upper(VGroup(
            caption("연말끼리 비교하면", 26),
            caption("→ 경향 사라짐", 26),
        ).arrange(DOWN, buff=0.2))
        legend = VGroup(*[
            VGroup(Dot(radius=0.05, color=col), caption(txt, 16, col)).arrange(RIGHT, buff=0.1)
            for txt, col in [("연말", YELLOW_MAIN), ("평시", GRAY_MID)]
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

        nar.at(1, "이렇게 어떤 변수를", lead=-0.8)
        verdict = VGroup(
            caption("고정했더니 경향이 사라짐", 26, GRAY_MID),
            VGroup(
                caption("= 독립", 30, RED_MAIN),
                caption("→ 선 지우기", 30),
            ).arrange(RIGHT, buff=0.3),
        ).arrange(DOWN, buff=0.3)
        upper(verdict)
        self.play(
            FadeOut(compare, shift=UP * 0.2),
            FadeIn(verdict, shift=UP * 0.2),
            td_edge.animate.set_stroke(RED_MAIN, width=7),
            run_time=0.7,
        )

        nar.at(1, "독립인지는", lead=-0.9)
        rule_box = VGroup(
            caption("조건부 독립 검정", 30),
            caption("p값 > 0.05  →  독립", 30, YELLOW_MAIN),
            VGroup(
                caption("p값: 고정하고 남은 상관이", 22, GRAY_MID),
                caption("우연히 나올 확률", 22, GRAY_MID),
            ).arrange(DOWN, buff=0.12),
        ).arrange(DOWN, buff=0.35).move_to(slot)
        self.play(
            FadeOut(verdict, shift=UP * 0.2),
            FadeOut(plot),
            FadeIn(rule_box[:2], shift=UP * 0.2),
            td_edge.animate.set_stroke(GRAY_MID, width=4),
            *set_conditioned(nodes["C"], False),
            run_time=0.7,
        )
        nar.at(1, "고정하고 남은", lead=-1.1)
        self.play(FadeIn(rule_box[2]), run_time=0.5)

        # ── Beat 2: 아무것도 고정하지 않고 검정 ───────────
        nar.at(2)
        stage = self._stage(0)
        self.play(FadeIn(stage, shift=DOWN * 0.2), FadeOut(rule_box), run_time=0.6)
        self.play(
            LaggedStart(
                *[e.animate(rate_func=there_and_back).set_stroke(WHITE, width=7) for e in edges.values()],
                lag_ratio=0.08,
            ),
            run_time=2.0,
        )
        none_tag = caption("지울 선 없음", 24, GRAY_MID).next_to(stage, DOWN, buff=0.3)
        self.play(FadeIn(none_tag), run_time=0.5)

        nar.at(2, "그래서 변수 하나")
        ledger_title = caption("sepset 기록", 26).move_to([LEDGER_X, 1.6, 0])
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
                nar.at(4)
                self.play(Transform(stage, self._stage(2)), run_time=0.6)
            nar.at(beat, phrase, lead=1.2)
            row = self._ledger_row(a, b, sep)
            row.set_y(anchor.get_bottom()[1] - 0.3 - row.height / 2)
            anchor = row
            rows[(a, b)] = row
            fast = (a, b) in {("T", "Y"), ("D", "Y")}
            self._remove_edge(edges, nodes, a, b, sep, row, fast)

        # ── Beat 5: sepset 기록 강조 ──────────────────────
        nar.at(5)
        ledger = VGroup(ledger_title, rule, *rows.values())
        frame = SurroundingRectangle(ledger, color=YELLOW_MAIN, buff=0.2, corner_radius=0.1)
        self.play(FadeOut(stage), Create(frame), run_time=0.8)
        nar.at(5, "광고와 자연 수요의 셉셋은", lead=1.3)
        td = rows[("T", "D")]
        others = [r for k, r in rows.items() if k != ("T", "D")]
        self.play(*[r.animate.set_opacity(0.3) for r in others], td.animate.scale(1.15), run_time=0.6)
        self.play(Indicate(td[2], color=WHITE, scale_factor=1.4), run_time=1.0)

        # ── Beat 6: 뼈대 ─────────────────────────────────
        nar.at(6)
        self.play(
            *[r.animate.set_opacity(1) for r in others],
            td.animate.scale(1 / 1.15),
            FadeOut(frame),
            run_time=0.8,
        )
        nar.at(6, "남은 선은")
        self.play(*[e.animate.set_stroke(WHITE, width=5) for e in edges.values()], run_time=0.8)
        skeleton_label = VGroup(
            caption("뼈대 (skeleton)", 36),
            caption("화살표는 아직 없음", 24, GRAY_MID),
        ).arrange(DOWN, buff=0.25).move_to(ledger)  # takes over the sepset ledger's spot
        nar.at(6, "이것을 뼈대라고", lead=-0.6)
        self.play(FadeOut(ledger), FadeIn(skeleton_label[0], shift=UP * 0.2), run_time=0.7)
        nar.at(6, "아직 화살표까지는")
        self.play(FadeIn(skeleton_label[1]), run_time=0.5)
        nar.finish()

    # ── helpers ────────────────────────────────────────
    def _stage(self, k):
        return caption(f"고정하는 변수: {k}개", 28).move_to([LEDGER_X, 3.0, 0])

    def _ledger_row(self, a, b, sep):
        pair = VGroup(
            Text(a, font=FONT, weight=FONT_WEIGHT, font_size=26, color=NODE_COLOR[a]),
            Text("–", font=FONT, weight=FONT_WEIGHT, font_size=26, color=GRAY_MID),
            Text(b, font=FONT, weight=FONT_WEIGHT, font_size=26, color=NODE_COLOR[b]),
        ).arrange(RIGHT, buff=0.15)
        given = caption("고정:", 22, GRAY_MID)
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
        mark = caption("독립", 22, RED_MAIN)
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
