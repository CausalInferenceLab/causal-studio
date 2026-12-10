from pathlib import Path

from manim import *

from videos.pc_algorithm.shared.common import (
    GRAPH_CENTER,
    GRAY_MID,
    LEDGER_X,
    NODE_COLOR,
    RED_MAIN,
    WHITE,
    YELLOW_MAIN,
    Narration,
    assoc_link,
    caption,
    ledger_panel,
    make_arrow,
    step_badge,
    make_edge,
    make_graph,
    set_conditioned,
)

from videos.pc_algorithm.shared.common import use_lang

use_lang("en")

# Measured against word timings of this English take.
CUE_LEADS = {
    'But looking at the record': 1.1,
    'So we draw arrows': -0.3,
    'Visitors is not in': 0.5,
    "but there's no direct": 0.2,
    'the correlation between': 0.3,
}
AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "04_collider_direction.timings.json"
SKELETON = [("C", "T"), ("C", "D"), ("T", "V"), ("D", "V"), ("V", "Y")]


class Scene04ColliderDirection(Scene):
    """
    Scene 04: collider direction (3단계: sepset으로 콜라이더 찾기)
    스크립트: videos/pc_algorithm/en/narration/04_collider_direction.txt
    참조 ipynb: 02_pc_algorithm_en cells 18-20, cell 11 (T, D | C, V 상관 되살아남)
    직전 Scene03 끝 화면(뼈대 + sepset 기록)에서 이어받는다.

    Beats: 1 3단계 제목 / 2 T – V – D 주목 / 3 기록에 V 없음 / 4 화살표
           5 C, V 고정 시 상관 되살아남 / 6 나머지 조합은 콜라이더 아님
    """

    def construct(self):
        nar = Narration(self, AUDIO, leads=CUE_LEADS)
        nodes, names = make_graph(NODE_COLOR, GRAPH_CENTER)
        edges = {e: make_edge(*e, center=GRAPH_CENTER, color=WHITE) for e in SKELETON}
        title, rule, rows = ledger_panel()
        ledger = VGroup(title, rule, *rows.values())

        # ── Beat 1 ───────────────────────────────────────
        self.play(
            FadeIn(VGroup(*edges.values(), *nodes.values(), *names.values())),
            FadeIn(ledger),
            run_time=0.8,
        )
        stage = step_badge(3)
        self.play(FadeIn(stage, shift=DOWN * 0.2), run_time=0.6)

        # ── Beat 2: T – V – D ────────────────────────────
        nar.at(2)
        dim = [nodes["C"], nodes["Y"], names["C"], names["Y"], edges[("C", "T")], edges[("C", "D")], edges[("V", "Y")]]
        self.play(*[m.animate.set_opacity(0.2) for m in dim], run_time=0.8)
        self.play(edges[("T", "V")].animate.set_color(YELLOW_MAIN), edges[("D", "V")].animate.set_color(YELLOW_MAIN), run_time=0.6)
        nar.at(2, "but there's no direct")
        gap = DashedLine(nodes["T"].get_center(), nodes["D"].get_center(), buff=0.4, dash_length=0.12)
        gap.set_stroke(GRAY_MID, width=3)
        no_edge = caption("No direct line", 22, GRAY_MID).next_to(gap, UP, buff=0.12)
        no_edge.add_background_rectangle(color=BLACK, opacity=0.9, buff=0.05)
        self.play(Create(gap), FadeIn(no_edge), run_time=0.7)

        # ── Beat 3: 기록에 V가 없다 ──────────────────────
        nar.at(3)
        hint = VGroup(
            caption("If chain or fork", 24, WHITE),
            caption("→ V must be in the record", 24, WHITE),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to([LEDGER_X, -2.6, 0])
        self.play(FadeIn(hint, shift=UP * 0.2), run_time=0.7)
        nar.at(3, "But looking at the record")
        td = rows[("T", "D")]
        others = [r for k, r in rows.items() if k != ("T", "D")]
        self.play(*[r.animate.set_opacity(0.25) for r in others], Indicate(td, color=WHITE, scale_factor=1.1), run_time=1.0)
        nar.at(3, "Visitors is not in")
        missing = caption("No V", 24, RED_MAIN).next_to(td, RIGHT, buff=0.3)
        self.play(FadeIn(missing, shift=LEFT * 0.2), run_time=0.6)

        # ── Beat 4: 콜라이더 → 화살표 ────────────────────
        nar.at(4)
        verdict = caption("→ collider", 30, YELLOW_MAIN).move_to(hint)
        self.play(Transform(hint, verdict), run_time=0.7)
        nar.at(4, "So we draw arrows")
        arrows = {e: make_arrow(*e, center=GRAPH_CENTER, color=YELLOW_MAIN) for e in [("T", "V"), ("D", "V")]}
        self.play(FadeOut(gap), FadeOut(no_edge), run_time=0.4)
        self.play(
            ReplacementTransform(edges.pop(("T", "V")), arrows[("T", "V")]),
            ReplacementTransform(edges.pop(("D", "V")), arrows[("D", "V")]),
            run_time=1.0,
        )

        # ── Beat 5: C, V 고정 → 상관 되살아남 ────────────
        nar.at(5)
        self.play(nodes["C"].animate.set_opacity(1), names["C"].animate.set_opacity(1), run_time=0.4)
        self.play(*set_conditioned(nodes["C"], True), *set_conditioned(nodes["V"], True), run_time=0.7)
        nar.at(5, "the correlation between")
        link = assoc_link(nodes["T"], nodes["D"], angle=TAU / 10)
        back = caption("Correlation returns", 22, YELLOW_MAIN).next_to(link, UP, buff=0.1)
        back.add_background_rectangle(color=BLACK, opacity=0.9, buff=0.05)
        self.play(Create(link), FadeIn(back), run_time=0.9)
        nar.at(5, "shows up in the data")
        self.play(Indicate(back, color=YELLOW_MAIN), run_time=0.8)

        # ── Beat 6: 나머지 조합 ──────────────────────────
        nar.at(6)
        rest = VGroup(
            caption("Other triples: the middle is recorded", 22, WHITE),
            caption("→ not a collider", 22, GRAY_MID),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT).move_to(hint)
        self.play(
            FadeOut(link), FadeOut(back), FadeOut(missing),
            *set_conditioned(nodes["C"], False), *set_conditioned(nodes["V"], False),
            # C was restored in beat 5; animating it again here would undo the unfill.
            *[m.animate.set_opacity(1) for m in dim if m not in (nodes["C"], names["C"])],
            *[r.animate.set_opacity(1) for r in others],
            *[a.animate.set_color(WHITE) for a in arrows.values()],
            Transform(hint, rest),
            run_time=0.9,
        )
        nar.finish()
