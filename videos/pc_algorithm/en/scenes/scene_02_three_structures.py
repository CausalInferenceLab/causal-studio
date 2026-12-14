from pathlib import Path

from manim import *

from videos.pc_algorithm.shared.common import (
    GRAY_MID,
    NODE_NAME,
    RED_MAIN,
    WHITE,
    YELLOW_MAIN,
    Narration,
    assoc_link,
    caption,
    free_arrow,
    make_free_node,
    set_conditioned,
)

from videos.pc_algorithm.shared.common import use_lang

use_lang("en")

# Measured against word timings of this English take.
CUE_LEADS = {
    'Ads and natural demand both': -0.3,
    'If visitors went up': -0.8,
    'Moving together means': 0.2,
    'This one difference': 0.5,
    'but if we fix visitors': -0.3,
    'if we fix year-end': 0.5,
    'normally move separately': -0.3,
}
AUDIO = Path(__file__).resolve().parents[1] / "build" / "audio" / "02_three_structures.timings.json"
PANEL_X = {"chain": -4.6, "fork": 0.0, "collider": 4.6}
# Only the middle node is colored: the lesson here is what fixing the middle does.
# Sky blue stays clear of yellow (association) and red (cut).
MID_COLOR = "#38BDF8"


def panel(kind):
    x = PANEL_X[kind]
    if kind == "chain":
        pts = {"T": (x, 1.4), "V": (x, 0.0), "Y": (x, -1.4)}
        edges, ends, mid = [("T", "V"), ("V", "Y")], ("T", "Y"), "V"
    elif kind == "fork":
        pts = {"C": (x, 1.2), "T": (x - 1.1, -0.6), "D": (x + 1.1, -0.6)}
        edges, ends, mid = [("C", "T"), ("C", "D")], ("T", "D"), "C"
    else:
        pts = {"T": (x - 1.1, 1.0), "D": (x + 1.1, 1.0), "V": (x, -0.8)}
        edges, ends, mid = [("T", "V"), ("D", "V")], ("T", "D"), "V"
    nodes = {
        k: make_free_node(k, [px, py, 0], color=MID_COLOR if k == mid else WHITE)
        for k, (px, py) in pts.items()
    }
    arrows = VGroup(*[free_arrow(nodes[a], nodes[b]) for a, b in edges])
    header = caption(kind, 34).move_to([x, 2.8, 0])
    # Gray Korean names, shown only while this panel is being explained.
    sides = {
        "chain": {"T": LEFT, "V": LEFT, "Y": LEFT},
        "fork": {"C": RIGHT, "T": LEFT, "D": RIGHT},
        "collider": {"T": LEFT, "D": DOWN, "V": RIGHT},
    }[kind]
    names = VGroup(*[
        caption(NODE_NAME[k], 20, GRAY_MID).next_to(nodes[k], d, buff=0.15) for k, d in sides.items()
    ])
    if kind == "collider":
        # Nudge 자연 수요 right, off the D→V arrow and inside the frame.
        names[1].shift(RIGHT * 0.4)
    # Chain ends are stacked vertically, so bend the link out to the side.
    angle = -TAU / 4 if kind == "chain" else (-TAU / 6 if kind == "fork" else TAU / 6)
    link = assoc_link(nodes[ends[0]], nodes[ends[1]], angle=angle)
    return header, nodes, arrows, link, mid, names


# Measured against word timings of the current take.
LOOP_LEADS = {"Ads increase visitors": 0.0, "if we fix year-end": 0.0}


class Scene02ThreeStructures(Scene):
    """
    Scene 02: three structures (chain, fork, collider)
    스크립트: videos/pc_algorithm/en/narration/02_three_structures.txt
    참조: book/causal_discovery/01_discovery_basics_ko.ipynb 1절

    노란 점선 = 두 변수가 함께 움직임(상관). 가운데를 색칠 = 그 변수를 고정.
    Beats: 1 세 가지 모양 / 2 chain / 3 fork / 4 collider / 5 정리
    """

    def construct(self):
        nar = Narration(self, AUDIO, leads=CUE_LEADS)
        # First sentence: graph shape decides how variables move together.
        idea = VGroup(
            caption("Graph shape", 32, WHITE),
            caption("→", 32, GRAY_MID),
            caption("How variables move together", 32, YELLOW_MAIN),
        ).arrange(RIGHT, buff=0.35)
        self.play(FadeIn(idea[0], shift=UP * 0.2), run_time=0.7)
        nar.at(1, "If the shape")
        self.play(FadeIn(idea[1:], shift=LEFT * 0.2), run_time=0.7)
        nar.at(1, "Moving together means")
        meaning = caption("= when one is large, the other tends to be large or small", 26, GRAY_MID)
        self.play(idea.animate.shift(UP * 0.4), run_time=0.4)
        meaning.next_to(idea, DOWN, buff=0.45)
        self.play(FadeIn(meaning, shift=UP * 0.15), run_time=0.6)
        nar.at(1, "There are only three")
        intro = caption("Three ways to connect three variables", 34)
        self.play(FadeOut(VGroup(idea, meaning), shift=UP * 0.2), FadeIn(intro, shift=UP * 0.2), run_time=0.8)

        results = {}
        prev_names = None
        prev_tag = None
        for beat, kind, together, fix_phrase in [
            (2, "chain", "Ads increase visitors", "If we fix visitors"),
            (3, "fork", "So ads and natural", "if we fix year-end"),
        ]:
            header, nodes, arrows, link, mid, names = panel(kind)
            nar.at(beat)
            # The previous panel's names and 끊김 tag leave as the next panel starts.
            leaving = [FadeOut(intro)] if kind == "chain" else [FadeOut(prev_names), FadeOut(prev_tag)]
            self.play(*leaving, FadeIn(header), FadeIn(VGroup(*nodes.values()), scale=0.9), FadeIn(names), run_time=0.7)
            self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.4), run_time=0.8)
            nar.at(beat, together, lead=LOOP_LEADS.get(together, 0.0))
            tag = caption("move together", 22, YELLOW_MAIN)
            if kind == "fork":
                tag.move_to([PANEL_X[kind], -1.5, 0])
            else:
                tag.next_to(link, RIGHT, buff=0.15)
            self.play(Create(link), FadeIn(tag), run_time=0.8)
            nar.at(beat, fix_phrase, lead=LOOP_LEADS.get(fix_phrase, 0.0))
            self.play(*set_conditioned(nodes[mid], True), run_time=0.6)
            cut = caption("broken", 24, RED_MAIN).move_to(tag)
            self.play(FadeOut(link), Transform(tag, cut), run_time=0.7)
            results[kind] = (header, nodes, arrows, tag)
            prev_names = names
            prev_tag = tag

        # ── Beat 4: collider ─────────────────────────────
        header, nodes, arrows, link, mid, names = panel("collider")
        nar.at(4)
        self.play(FadeOut(prev_names), FadeOut(prev_tag), FadeIn(header), FadeIn(VGroup(*nodes.values()), scale=0.9), FadeIn(names), run_time=0.7)
        nar.at(4, "Ads and natural demand both")
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.4), run_time=0.9)
        nar.at(4, "normally move separately")
        tag = caption("move separately", 22, GRAY_MID).move_to([PANEL_X["collider"], 1.8, 0])
        self.play(FadeIn(tag), run_time=0.6)
        nar.at(4, "but if we fix visitors")
        self.play(*set_conditioned(nodes[mid], True), run_time=0.6)
        joined = caption("connected", 24, YELLOW_MAIN).move_to(tag)
        self.play(Create(link), Transform(tag, joined), run_time=0.8)
        nar.at(4, "If visitors went up")
        why = VGroup(
            caption("Visitors up 150%", 20, GRAY_MID),
            caption("and ads were low", 20, WHITE),
            caption("→ demand must have been high", 20, WHITE),
        ).arrange(DOWN, buff=0.12).move_to([PANEL_X["collider"], -2.1, 0])
        self.play(FadeIn(why, shift=UP * 0.15), run_time=0.7)
        results["collider"] = (header, nodes, arrows, tag)

        # ── Beat 5: 정리 ─────────────────────────────────
        nar.at(5)
        self.play(FadeOut(why), FadeOut(names), FadeOut(tag), run_time=0.4)
        summary = {}
        for kind, text, color in [
            ("chain", "Fix middle → broken", RED_MAIN),
            ("fork", "Fix middle → broken", RED_MAIN),
            ("collider", "Fix middle → connected", YELLOW_MAIN),
        ]:
            summary[kind] = caption(text, 24, color).move_to([PANEL_X[kind], -2.7, 0])
        self.play(FadeIn(summary["chain"]), FadeIn(summary["fork"]), run_time=0.7)
        nar.at(5, "and colliders connect")
        self.play(FadeIn(summary["collider"]), run_time=0.6)
        nar.at(5, "This one difference")
        box = SurroundingRectangle(
            VGroup(results["collider"][0], *results["collider"][1].values(), summary["collider"]),
            color=YELLOW_MAIN, buff=0.25, corner_radius=0.1,
        )
        self.play(
            Create(box),
            *[m.animate.set_opacity(0.35) for k in ("chain", "fork") for m in (results[k][0], results[k][2], summary[k])],
            run_time=0.8,
        )
        nar.finish()
