from collections import Counter
from math import prod

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class Day01:
    IDS = [
        57, 57, 55, 57, 76, 78, 57,
        45, 43, 78, 43, 76, 43, 78,
        57, 45, 57, 76, 43, 43, 76,
    ]

    def build(self, chosen):
        self.camera.background_color = BACKGROUND

        numbers = VGroup(
            *(Text(str(n), font=FONT, weight=WEIGHT, font_size=52, color=MUTED) for n in self.IDS)
        )
        numbers.arrange_in_grid(rows=3, buff=(0.7, 0.7)).shift(DOWN * 0.7)

        factors = [str(n) for n in chosen]
        product = Text(
            f"{' × '.join(factors)} = {prod(chosen)}",
            font=FONT,
            weight=WEIGHT,
            font_size=60,
            color=WHITE,
        ).to_edge(UP, buff=0.9)

        terms = []
        written = 0
        for factor, color in zip(factors, HIGHLIGHTS):
            start = written + (1 if written else 0)
            end = start + len(factor)
            product[start:end].set_color(color)
            terms.append(product[written:end])
            written = end
        return numbers, terms, product[written:]

    def highlight(self, numbers, value, color):
        return [
            m.animate.set_color(color).scale(1.2)
            for n, m in zip(self.IDS, numbers)
            if n == value
        ]


class day_1_1_common(Day01, Scene):
    def construct(self):
        counts = Counter(self.IDS)
        top = sorted(counts, key=lambda n: (counts[n], n), reverse=True)[:3]
        numbers, terms, result = self.build(top)

        self.play(FadeIn(numbers), run_time=0.7)
        for value, term, color in zip(top, terms, HIGHLIGHTS):
            self.play(*self.highlight(numbers, value, color), run_time=0.5)
            self.play(Write(term), run_time=0.4)
            self.wait(0.1)
        self.wait(0.9)
        self.play(Write(result), run_time=0.5)
        self.wait(0.8)


class day_1_2_rare(Day01, Scene):
    def construct(self):
        counts = Counter(self.IDS)
        bottom = sorted(counts, key=lambda n: (counts[n], -n))[:3]
        numbers, terms, result = self.build(bottom)

        self.play(FadeIn(numbers), run_time=0.3)
        self.play(
            *(
                animation
                for value, color in zip(bottom, HIGHLIGHTS)
                for animation in self.highlight(numbers, value, color)
            ),
            run_time=0.5,
        )
        self.wait(0.3)
        self.play(Write(VGroup(*terms, result), lag_ratio=0), run_time=0.4)
        self.wait(0.7)
