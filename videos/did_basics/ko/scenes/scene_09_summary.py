from manim import (
    ReplacementTransform, DOWN, LEFT, ORIGIN, RIGHT, UP, Create, Dot, FadeIn, FadeOut, Group, MathTex, Square, VGroup, VMobject,
)

from videos.did_basics.shared.common import (
    BOLD, CONTROL, EFFECT, INK, MUTED, BasicsScene, at, label, top_text,
)


def check_mark(box):
    mark = VMobject(color=EFFECT, stroke_width=5).set_points_as_corners([
        box.get_center() + [-0.13, 0.0, 0], box.get_center() + [-0.03, -0.12, 0], box.get_center() + [0.16, 0.14, 0]])
    return mark


class Summary(BasicsScene):
    script = "09_summary"
    preview_durations = (18.9, 9.5, 22.5, 15.0)
    tail = 1.6

    def animate_explanation(self):
        lines = VGroup(
            label("1   효과 = 실제 예약 − 보이지 않는 가상의 예약", 28),
            label("2   DID는 대조군이 늘어난 폭으로 점선을 그린다", 28),
            label("3   평행추세 가정이 맞을 때만 믿을 수 있다", 28),
        ).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(ORIGIN)
        with self.clock.beat():
            self.play(FadeIn(top_text("핵심은 세 가지", 36, INK, BOLD)), run_time=0.7)
            for i, line in enumerate(lines):
                self.wait(1.5 if i == 0 else 3.5)
                self.play(FadeIn(line, shift=RIGHT * 0.15), run_time=0.8)

        # 숫자 식이 같은 자리의 기호로 바뀐다 (참여 매장=흰색, 대조군=하늘색, 순증분=노랑)
        colors = {0: EFFECT, 3: INK, 5: INK, 9: CONTROL, 11: CONTROL}
        numbers = MathTex(r"1{,}000", "=", "(", r"12{,}000", "-", r"10{,}000", ")", "-",
                          "(", r"9{,}000", "-", r"8{,}000", ")", font_size=50, color=INK)
        formula = MathTex(r"\hat{\tau}", "=", "(", r"\bar{Y}_{T,\mathrm{post}}", "-", r"\bar{Y}_{T,\mathrm{pre}}", ")", "-",
                          "(", r"\bar{Y}_{C,\mathrm{post}}", "-", r"\bar{Y}_{C,\mathrm{pre}}", ")", font_size=50, color=INK)
        for k, color in colors.items():
            numbers[k].set_color(color)
            formula[k].set_color(color)
        legend = label("T 참여 매장,  C 대조군,  pre 기획전 전,  post 기획전 기간", 22, MUTED)
        block = VGroup(formula, legend).arrange(DOWN, buff=0.35).move_to(at(0, -2.3))
        numbers.move_to(formula)
        with self.clock.beat():
            self.play(lines.animate.scale(0.82).move_to(at(0, 1.1)), run_time=0.8)
            self.play(FadeIn(numbers, shift=UP * 0.1), run_time=0.8)
            self.wait(1.2)
            self.play(*[ReplacementTransform(numbers[k], formula[k]) for k in range(len(formula))], run_time=1.6)
            self.cue("chime")
            self.play(FadeIn(legend), run_time=0.6)

        items = ["기획전 전 여러 주 동안 두 집단이 나란히 움직였나",
                 "기획전 기간에 참여 매장에만 겹친 행사는 없었나",
                 "대조군이 참여 매장과 충분히 닮았나"]
        rows = VGroup(*[VGroup(Square(0.42, color=MUTED, stroke_width=2.5), label(t, 28)).arrange(RIGHT, buff=0.35)
                        for t in items]).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(ORIGIN)
        with self.clock.beat():
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.7)
            self.play(FadeIn(top_text("DID 결과를 볼 때 확인할 세 가지", 34, INK, BOLD)), FadeIn(rows), run_time=0.9)
            for i, row in enumerate(rows):
                self.wait(2.5 if i == 0 else 3.5)
                self.play(Create(check_mark(row[0])), run_time=0.6)

        popular = VGroup(*[Dot(at(x, y), radius=0.11, color=INK) for x, y in
                           [(1.6, 1.4), (2.3, 1.9), (2.9, 1.2), (3.4, 1.7), (2.1, 1.0)]])
        others = VGroup(*[Dot(at(x, y), radius=0.09, color=CONTROL).set_opacity(0.8) for x, y in
                          [(-4.0, -1.2), (-3.2, -0.6), (-2.5, -1.6), (-1.8, -0.9), (-3.6, -2.0), (-1.2, -1.7),
                           (-0.6, -1.1), (-2.2, -2.3), (-4.6, -0.5), (-0.2, -2.0)]])
        tags = VGroup(label("인기 매장", 24, INK).next_to(popular, UP, buff=0.25),
                      label("닮지 않은 매장들", 24, CONTROL).next_to(others, DOWN, buff=0.25))
        card = VGroup(label("다음 편", 26, MUTED), label("DID (2)  닮은 대조군이 없다면?", 40, EFFECT, BOLD),
                      label("가상의 쌍둥이 대조군 만들기", 26, INK)).arrange(DOWN, buff=0.2)
        card.move_to(at(0, -0.1))
        with self.clock.beat():
            self.play(FadeOut(Group(*self.mobjects)), run_time=0.6)
            self.play(FadeIn(popular, lag_ratio=0.1), FadeIn(others, lag_ratio=0.05), FadeIn(tags), run_time=1.4)
            self.wait(4.5)
            self.play(others.animate.arrange_in_grid(2, 5, buff=0.18).move_to(at(2.5, -0.4)), run_time=1.6)
            self.wait(1.0)
            self.play(FadeOut(VGroup(popular, others, tags)), FadeIn(card, shift=UP * 0.1), run_time=1.0)
