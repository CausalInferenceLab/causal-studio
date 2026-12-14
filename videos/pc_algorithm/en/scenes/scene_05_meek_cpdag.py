from pathlib import Path

from manim import *

from videos.pc_algorithm.shared.common import (
    GRAPH_CENTER,
    GRAY_MID,
    GREEN_OK,
    LEDGER_X,
    NODE_COLOR,
    RED_MAIN,
    WHITE,
    YELLOW_MAIN,
    Narration,
    caption,
    free_arrow,
    ledger_panel,
    make_arrow,
    step_badge,
    make_edge,
    make_free_node,
    make_graph,
)

from videos.pc_algorithm.shared.common import use_lang

use_lang("en")

# Measured against word timings of this English take.
CUE_LEADS = {
    'But ads and sales': -0.4,
    'If that were the case': -0.5,
    'If the arrow pointed': 0.4,
    "It isn't a single": -0.2,
    "That's a contradiction": 0.4,
    'The only thing ruled out': -0.4,
    'a Meek rule': 0.4,
    "or there's a chain": 0.4,
    'so we already decided': 0.2,
    'the direction has to': 0.3,
    'the two lines from': -0.2,
    'visitors and sales': -0.5,
    'visitors would become': 0.2,
}
AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "05_meek_cpdag.timings.json"
MINI_R = 0.28


def mini_tcd(kind, center):
    """T – C – D in a row with the given orientation."""
    pts = {"T": center + LEFT * 1.0, "C": center, "D": center + RIGHT * 1.0}
    nodes = {k: make_free_node(k, p, radius=MINI_R, font_size=24) for k, p in pts.items()}
    for n in nodes.values():
        n[0].set_stroke(width=3)
    pairs = {
        "fork": [("C", "T"), ("C", "D")],
        "chain_r": [("T", "C"), ("C", "D")],
        "chain_l": [("D", "C"), ("C", "T")],
        "collider": [("T", "C"), ("D", "C")],
    }[kind]
    arrows = VGroup(*[free_arrow(nodes[a], nodes[b], radius=MINI_R) for a, b in pairs])
    for a in arrows:
        a.set_stroke(width=3)
    return VGroup(arrows, *nodes.values())


class Scene05MeekCpdag(Scene):
    """
    Scene 05: Meek rule and CPDAG (4단계, 최종 산출물)
    스크립트: videos/pc_algorithm/en/narration/05_meek_cpdag.txt
    참조 ipynb: 02_pc_algorithm_en cells 21, 23
    직전 Scene04 끝 화면(T → V ← D, sepset 기록)에서 이어받는다.

    Beats: 1 남은 선 세 개 / 2 Y → V 가정의 모순 → V → Y (Meek)
           3 C 주변 후보 네 개 중 세 개가 같은 흔적 / 4 CPDAG
    """

    def construct(self):
        nar = Narration(self, AUDIO, leads=CUE_LEADS)
        nodes, names = make_graph(NODE_COLOR, GRAPH_CENTER)
        lines = {e: make_edge(*e, center=GRAPH_CENTER, color=WHITE) for e in [("C", "T"), ("C", "D"), ("V", "Y")]}
        arrows = {e: make_arrow(*e, center=GRAPH_CENTER) for e in [("T", "V"), ("D", "V")]}
        title, rule, rows = ledger_panel()
        ledger = VGroup(title, rule, *rows.values())

        # ── Beat 1: 남은 선 세 개 ────────────────────────
        self.play(
            FadeIn(VGroup(*lines.values(), *arrows.values(), *nodes.values(), *names.values())),
            FadeIn(ledger),
            run_time=0.8,
        )
        badge = step_badge(4)
        self.play(FadeIn(badge, shift=DOWN * 0.2), run_time=0.6)
        nar.at(1, "visitors and sales")
        self.play(Indicate(lines[("V", "Y")], color=YELLOW_MAIN, scale_factor=1.0), run_time=1.0)
        nar.at(1, "the two lines from")
        self.play(
            Indicate(lines[("C", "T")], color=YELLOW_MAIN, scale_factor=1.0),
            Indicate(lines[("C", "D")], color=YELLOW_MAIN, scale_factor=1.0),
            run_time=1.0,
        )

        # ── Beat 2: Y → V 라면? ──────────────────────────
        nar.at(2)
        dim = [nodes["C"], names["C"], nodes["D"], names["D"], lines[("C", "T")], lines[("C", "D")], arrows[("D", "V")]]
        self.play(*[m.animate.set_opacity(0.2) for m in dim], run_time=0.7)
        nar.at(2, "If the arrow pointed")
        wrong = make_arrow("Y", "V", center=GRAPH_CENTER, color=RED_MAIN)
        wrong_dashed = DashedVMobject(wrong, num_dashes=8)
        self.play(FadeOut(lines[("V", "Y")]), FadeIn(wrong_dashed), run_time=0.7)
        nar.at(2, "visitors would become")
        guess = caption("T → V ← Y ?", 26, RED_MAIN).next_to(nodes["V"], LEFT, buff=0.5).shift(DOWN * 0.5)
        self.play(arrows[("T", "V")].animate.set_color(RED_MAIN), FadeIn(guess), run_time=0.7)

        nar.at(2, "But ads and sales")
        ty = rows[("T", "Y")]
        others = [r for k, r in rows.items() if k != ("T", "Y")]
        self.play(*[r.animate.set_opacity(0.25) for r in others], Indicate(ty, color=WHITE, scale_factor=1.1), run_time=1.0)
        nar.at(2, "so we already decided")
        has_v = caption("V recorded → not a collider", 24, GREEN_OK).move_to([LEDGER_X, -1.9, 0])
        self.play(FadeIn(has_v, shift=UP * 0.1), run_time=0.6)

        nar.at(2, "That's a contradiction")
        cross = Cross(wrong_dashed, stroke_color=RED_MAIN, stroke_width=6).scale(0.6)
        self.play(Create(cross), run_time=0.5)
        nar.at(2, "the direction has to")
        right = make_arrow("V", "Y", center=GRAPH_CENTER, color=YELLOW_MAIN)
        self.play(FadeOut(wrong_dashed), FadeOut(cross), FadeOut(guess),
                  arrows[("T", "V")].animate.set_color(WHITE), run_time=0.5)
        self.play(GrowArrow(right), run_time=0.7)
        nar.at(2, "a Meek rule")
        meek = caption("Meek rule", 28, YELLOW_MAIN).move_to([LEDGER_X, -2.6, 0])
        self.play(FadeIn(meek, shift=UP * 0.2), run_time=0.6)

        # ── Beat 3: C 주변은 정할 수 없다 ────────────────
        nar.at(3)
        self.play(
            FadeOut(ledger), FadeOut(has_v), FadeOut(meek),
            right.animate.set_color(WHITE),
            *[m.animate.set_opacity(1) for m in dim],
            run_time=0.7,
        )
        for m in (nodes["C"], nodes["D"]):
            m[0].set_fill(BLACK, opacity=1)
        # Only the C side matters here, so push V, Y and their arrows into the background.
        back = [nodes["V"], names["V"], nodes["Y"], names["Y"], arrows[("T", "V")], arrows[("D", "V")], right]
        self.play(
            *[m.animate.set_opacity(0.2) for m in back],
            lines[("C", "T")].animate.set_color(YELLOW_MAIN),
            lines[("C", "D")].animate.set_color(YELLOW_MAIN),
            FadeIn(stage := caption("Directions of the two year-end lines?", 28, YELLOW_MAIN).move_to([LEDGER_X, 3.0, 0])),
            run_time=0.6,
        )
        spots = {
            "fork": np.array([2.55, 1.5, 0]), "chain_r": np.array([5.4, 1.5, 0]),
            "chain_l": np.array([2.55, -0.9, 0]), "collider": np.array([5.4, -0.9, 0]),
        }
        minis = {k: mini_tcd(k, p) for k, p in spots.items()}
        nar.at(3, "Whether year-end")
        self.play(FadeIn(minis["fork"], scale=0.9), run_time=0.6)
        nar.at(3, "or there's a chain")
        self.play(FadeIn(minis["chain_r"], scale=0.9), FadeIn(minis["chain_l"], scale=0.9), run_time=0.7)
        nar.at(3, "Either way")
        tags = VGroup(*[
            caption("Fix C → independent", 18, GREEN_OK).next_to(minis[k], DOWN, buff=0.2)
            for k in ("fork", "chain_r", "chain_l")
        ])
        self.play(LaggedStart(*[FadeIn(t) for t in tags], lag_ratio=0.3), run_time=1.0)
        nar.at(3, "The only thing ruled out")
        self.play(FadeIn(minis["collider"], scale=0.9), run_time=0.6)
        nar.at(3, "If that were the case")
        x = Cross(minis["collider"], stroke_color=RED_MAIN, stroke_width=5).scale(0.6)
        no = VGroup(
            caption("T, D would", 20, RED_MAIN),
            caption("move apart", 20, RED_MAIN),
        ).arrange(DOWN, buff=0.08).next_to(minis["collider"], DOWN, buff=0.2)
        self.play(Create(x), FadeIn(no), run_time=0.8)

        # ── Beat 4: CPDAG ────────────────────────────────
        nar.at(4)
        self.play(
            FadeOut(VGroup(*minis.values(), tags, x, no)), FadeOut(stage),
            *[m.animate.set_opacity(1) for m in back],
            run_time=0.6,
        )
        # set_opacity(1) also fills the node discs; restore the black fill.
        for m in (nodes["V"], nodes["Y"]):
            m[0].set_fill(BLACK, opacity=1)
        name = caption("CPDAG", 48, WHITE).move_to([LEDGER_X, 1.6, 0])
        parts = caption("Arrows + undirected lines", 24, GRAY_MID).next_to(name, DOWN, buff=0.3)
        self.play(FadeIn(name, scale=0.9), FadeIn(parts), run_time=0.8)
        nar.at(4, "It isn't a single")
        bundle = VGroup(
            caption("Not one correct graph,", 26, WHITE),
            caption("but candidates that fit the data", 26, YELLOW_MAIN),
        ).arrange(DOWN, buff=0.15).next_to(parts, DOWN, buff=0.6)
        self.play(FadeIn(bundle, shift=UP * 0.2), run_time=0.8)
        nar.at(4, "An undirected line isn't")
        # Sits at the bottom of the right column, under the CPDAG explanation.
        honest = VGroup(
            caption("Undirected line", 24, WHITE),
            caption("= where the data can't decide", 24, YELLOW_MAIN),
        ).arrange(DOWN, buff=0.12).next_to(bundle, DOWN, buff=0.6)
        self.play(
            Indicate(lines[("C", "T")], color=YELLOW_MAIN, scale_factor=1.0),
            Indicate(lines[("C", "D")], color=YELLOW_MAIN, scale_factor=1.0),
            FadeIn(honest),
            run_time=1.0,
        )
        nar.finish()
