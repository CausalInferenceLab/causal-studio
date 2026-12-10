from manim import DOWN, LEFT, RIGHT, UP, UR, Create, FadeIn, FadeOut, VGroup

from videos.did_basics.shared.common import (
    BOLD, EFFECT, INK, MUTED, BasicsScene, goal_card, label, numeral,
)


class Opening(BasicsScene):
    script = "01_opening"
    preview_durations = (8.6, 14.8, 13.7)

    def animate_explanation(self):
        c = self.chart
        big = numeral(2000, size=130, color=EFFECT, sign=True)
        unit = label("건", 64, EFFECT, BOLD).next_to(big, RIGHT, buff=0.18, aligned_edge=DOWN)
        head = VGroup(big, unit).move_to(UP * 0.5)
        caption = label("기획전 뒤 늘어난 예약", 36, MUTED).next_to(head, UP, buff=0.4)
        question = label("그대로 기획전 성과라고 불러도 될까?", 40, INK).next_to(head, DOWN, buff=0.7)

        with self.clock.beat():
            self.play(FadeIn(caption, shift=UP * 0.1), FadeIn(head, scale=0.85), run_time=1.0)
            self.wait(1.6)
            self.play(FadeIn(question, shift=UP * 0.1), run_time=0.8)

        with self.clock.beat():
            self.play(FadeOut(question), FadeOut(caption), head.animate.scale(0.32).to_corner(UR, buff=0.45), run_time=1.0)
            self.play(Create(c.time_rule), FadeIn(c.dates), FadeIn(c.unit), run_time=1.0)
            self.wait(2.2)
            self.play(FadeIn(c.treated_from, scale=0.8), run_time=0.7)
            self.wait(3.2)
            self.play(FadeIn(c.treated_to, scale=0.8), run_time=0.7)
            self.play(Create(c.treated_line), FadeIn(c.treated_name), run_time=1.2)

        with self.clock.beat():
            self.play(FadeOut(head), FadeIn(c.treat_growth), run_time=1.0)
            mark = label("?", 64, EFFECT, BOLD).next_to(c.treat_growth[1], UP, buff=0.25)
            self.play(FadeIn(mark, scale=1.4), run_time=0.6)
            self.wait(5.5)
            self.play(FadeIn(goal_card(), shift=DOWN * 0.1), run_time=0.8)
