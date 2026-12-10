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
    caption,
    ghost_node,
    make_arrow,
    make_edge,
    make_graph,
    check_mark,
    corner_badge,
    step_list,
)

from videos.pc_algorithm.shared.common import use_lang

use_lang("en")

PANEL_X = 1.9  # right panel left edge, clear of the D label
PANEL_W = 4.6
# Measured against word timings of this English take.
CUE_LEADS = {
    'All the directions': 0.5,
    'It also needs': 0.3,
    "Let's run PC": 0.3,
    "Now let's look at": -0.4,
    'One missing variable': 0.2,
    'Second, it connects': 0.6,
    'Third, the result': 0.8,
    "What if we hadn't": 0.3,
    'With no starting point': 0.5,
    'because year-end, which': 0.2,
    'four steps of the PC': 0.3,
    'no hidden confounding': 0.5,
    "that is, 'we": 0.3,
    'we can no longer check': 0.6,
    'with colliders and Meek': 1.3,
    'without experiments': 0.5,
}
AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "06_hidden_confounder.timings.json"


class Scene06HiddenConfounder(Scene):
    """
    Scene 06: hidden confounder and wrap-up
    스크립트: videos/pc_algorithm/en/narration/06_hidden_confounder.txt
    참조 ipynb: 02_pc_algorithm_en cells 25-26, 31-34 (C 없이 PC: T–D, T–V, D–V, V–Y 모두 무방향)
    직전 Scene05 끝 화면(CPDAG)에서 이어받는다.

    Beats: 1 가정 / 2 C를 기록하지 않음 / 3 가짜 선, 방향 소실 
           4 세 줄 요약 / 5 마무리 인사
    """

    def construct(self):
        nar = Narration(self, AUDIO, leads=CUE_LEADS)
        # Plain white graph: here color is reserved for what breaks (red) and the takeaway (yellow).
        nodes, names = make_graph(NODE_COLOR, GRAPH_CENTER, color=WHITE)
        c_lines = {e: make_edge(*e, center=GRAPH_CENTER, color=WHITE) for e in [("C", "T"), ("C", "D")]}
        arrows = {e: make_arrow(*e, center=GRAPH_CENTER) for e in [("T", "V"), ("D", "V"), ("V", "Y")]}
        graph = VGroup(*c_lines.values(), *arrows.values(), *nodes.values(), *names.values())

        # ── Beat 1: 네 단계 끝 → 주의할 점 ───────────────
        # Close the four steps with check marks, then switch the corner badge
        # from STEP to a red caution tag so viewers see a new topic starts.
        steps = step_list().move_to(ORIGIN)
        steps_title = caption("The four steps of PC", 34).next_to(steps, UP, buff=0.7)
        self.play(FadeIn(steps_title, shift=DOWN * 0.2), FadeIn(steps), run_time=0.7)
        nar.at(1, "four steps of the PC")
        # One check column, lined up past the longest step name.
        check_x = steps.get_right()[0] + 0.5
        checks = VGroup(*[check_mark().move_to([check_x, row.get_center()[1], 0]) for row in steps])
        self.play(LaggedStart(*[Create(c) for c in checks], lag_ratio=0.35), run_time=1.4)
        nar.at(1, "Now let's look at")
        caution = corner_badge("CAUTION", "PC's assumption", RED_MAIN)
        self.play(FadeOut(VGroup(steps_title, steps, checks)), FadeIn(caution, shift=DOWN * 0.2), run_time=0.7)

        # ── Beat 1: 가정 ─────────────────────────────────
        # Right panel: one left-aligned column. The assumption lives in a card
        # on top; a single slot under it swaps one idea at a time.
        self.play(FadeIn(graph), run_time=0.8)
        nar.at(1, "no hidden confounding")
        assume_text = VGroup(
            caption("Assumption", 22, GRAY_MID),
            caption("No hidden confounding", 26, WHITE),
            caption("= all confounders measured", 20, GRAY_MID),
        ).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        card = RoundedRectangle(
            width=PANEL_W, height=assume_text.height + 0.6, corner_radius=0.15,
            stroke_color=GRAY_MID, stroke_width=2,
        )
        card.move_to([PANEL_X + PANEL_W / 2, 2.35, 0])
        assume_text.move_to(card).align_to(card, LEFT).shift(RIGHT * 0.35)
        self.play(Create(card), FadeIn(assume_text[:2], shift=DOWN * 0.15), run_time=0.7)
        nar.at(1, "that is, 'we")
        self.play(FadeIn(assume_text[2]), run_time=0.5)

        def slot_item(item):
            # Every slot item hangs from the same top-left point under the card.
            return item.next_to(card, DOWN, buff=0.7).align_to(card, LEFT).shift(RIGHT * 0.35)

        # ── Beat 2: C를 기록하지 않았다면 ────────────────
        nar.at(2, "What if we hadn't")
        ghost = ghost_node("C", GRAPH_CENTER, color=GRAY_MID)
        ghost_name = VGroup(
            caption("Year-end (not recorded)", 22, GRAY_MID),
            caption("= hidden confounder", 22, RED_MAIN),
        ).arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(ghost, RIGHT, buff=0.3)
        strike = Line(
            assume_text[1].get_left() + LEFT * 0.08, assume_text[1].get_right() + RIGHT * 0.08,
            stroke_color=RED_MAIN, stroke_width=4,
        )
        broken = caption("✗ Broken", 24, RED_MAIN)
        broken.align_to(card, RIGHT).shift(LEFT * 0.35).set_y(assume_text[0].get_y())
        self.play(
            ReplacementTransform(nodes["C"], ghost),
            ReplacementTransform(names["C"], ghost_name[0]),
            *[FadeOut(l) for l in c_lines.values()],
            run_time=1.0,
        )
        self.play(
            FadeIn(ghost_name[1]),
            assume_text[1].animate.set_color(GRAY_MID),
            Create(strike),
            card.animate.set_stroke(RED_MAIN),
            FadeIn(broken),
            run_time=0.7,
        )
        nar.at(2, "Let's run PC")
        rerun = slot_item(caption("Rerun PC without year-end", 24, WHITE))
        self.play(FadeIn(rerun, shift=UP * 0.15), run_time=0.6)

        # ── Beat 3: 가짜 선, 방향 소실 ───────────────────
        nar.at(3, "A fake line")
        fake = make_edge("T", "D", center=GRAPH_CENTER, color=RED_MAIN).set_stroke(width=5)
        fake_tag = caption("Fake line", 24, RED_MAIN).next_to(fake, UP, buff=0.1)
        fake_tag.add_background_rectangle(color=BLACK, opacity=0.9, buff=0.05)
        self.play(Create(fake), FadeIn(fake_tag), run_time=0.8)
        nar.at(3, "because year-end, which")
        why_fake = slot_item(VGroup(
            caption("Year-end, the separator,", 26, WHITE),
            caption("is not in the data", 26, WHITE),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        self.play(FadeOut(rerun, shift=UP * 0.15), FadeIn(why_fake, shift=UP * 0.15), run_time=0.6)

        nar.at(3, "All the directions")
        lines = {e: make_edge(*e, center=GRAPH_CENTER, color=WHITE) for e in arrows}
        self.play(*[ReplacementTransform(arrows[e], lines[e]) for e in arrows], run_time=1.0)
        nar.at(3, "we can no longer check")
        tri = VGroup(lines[("T", "V")], lines[("D", "V")], fake)
        no_dir = slot_item(VGroup(
            caption("Can't check whether", 26, WHITE),
            caption("visitors is a collider", 26, WHITE),
            caption("→ no starting point for arrows", 22, GRAY_MID),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        self.play(
            Indicate(tri, color=YELLOW_MAIN, scale_factor=1.0),
            FadeOut(why_fake, shift=UP * 0.15), FadeIn(no_dir[:2], shift=UP * 0.15),
            run_time=1.0,
        )
        nar.at(3, "With no starting point")
        self.play(FadeIn(no_dir[2]), run_time=0.5)
        nar.at(3, "One missing variable")
        punch = slot_item(VGroup(
            caption("One missing variable", 24, YELLOW_MAIN),
            caption("breaks all direction inference", 24, YELLOW_MAIN),
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT))
        self.play(FadeOut(no_dir, shift=UP * 0.15), FadeIn(punch, shift=UP * 0.15), run_time=0.7)

        # ── Beat 4: 세 줄 요약 ───────────────────────────
        nar.at(4)
        everything = Group(*self.mobjects)
        self.play(FadeOut(everything), run_time=0.6)
        head = caption("The PC algorithm in three lines", 36).to_edge(UP, buff=0.8)
        self.play(FadeIn(head, shift=DOWN * 0.2), run_time=0.6)

        items = [
            ("Finds a causal graph from independence alone", "No experiments, only observational data"),
            ("Deletes lines into a skeleton, then orients arrows", "Conditional independence test → Check colliders → Apply Meek rules"),
            ("The result is a set of candidates (CPDAG)", "Assumes no hidden confounding · final review needs domain knowledge"),
        ]
        rows = VGroup()
        for k, (main, sub) in enumerate(items, start=1):
            badge = VGroup(
                Circle(radius=0.3, color=YELLOW_MAIN, stroke_width=3),
                caption(str(k), 28, YELLOW_MAIN),
            )
            text = VGroup(caption(main, 30, WHITE), caption(sub, 22, GRAY_MID)).arrange(
                DOWN, buff=0.15, aligned_edge=LEFT
            )
            rows.add(VGroup(badge, text).arrange(RIGHT, buff=0.4))
        rows.arrange(DOWN, buff=0.6, aligned_edge=LEFT).next_to(head, DOWN, buff=0.8)
        rows.set_x(0)

        # Leads come from word timings of this take: the first summary
        # sentence is read slowly, so later cues sit well after their estimate.
        cues = [("First, the PC", 0.0, "without experiments", 0.0), ("Second, it connects", 0.0, "with colliders and Meek", 0.0), ("Third, the result", 0.0, "It also needs", 0.0)]
        for row, (main_cue, main_lead, sub_cue, sub_lead) in zip(rows, cues):
            nar.at(4, main_cue, lead=main_lead)
            self.play(FadeIn(row[0], scale=0.8), FadeIn(row[1][0], shift=RIGHT * 0.2), run_time=0.6)
            nar.at(4, sub_cue, lead=sub_lead)
            self.play(FadeIn(row[1][1]), run_time=0.5)

        # ── Beat 5: 마무리 인사 ──────────────────────────
        nar.at(5)
        thanks = caption("Thanks for watching", 28, WHITE).to_edge(DOWN, buff=0.6)
        self.play(FadeIn(thanks, shift=UP * 0.2), run_time=0.6)
        nar.finish(tail=1.5)
