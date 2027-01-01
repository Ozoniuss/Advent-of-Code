from collections import Counter
from math import prod

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_1(Scene):
    IDS = [
        57, 57, 55, 57, 76, 78, 57,
        45, 43, 78, 43, 76, 43, 78,
        57, 45, 57, 76, 43, 43, 76,
    ]

    def build_numbers(self):
        numbers = VGroup(
            *(Text(str(n), font=FONT, weight=WEIGHT, font_size=52, color=MUTED) for n in self.IDS)
        )
        return numbers.arrange_in_grid(rows=3, buff=(0.7, 0.7)).shift(DOWN * 0.7)

    def build_product(self, chosen):
        factors = [str(n) for n in chosen]
        product = Text(
            f"{' × '.join(factors)} = {prod(chosen)}",
            font=FONT,
            weight=WEIGHT,
            font_size=60,
            color=WHITE,
        ).to_edge(UP, buff=0.9)

        start = 0
        for factor, color in zip(factors, HIGHLIGHTS):
            end = start + len(factor)
            product[start:end].set_color(color)
            start = end + 1  # skip the × sign
        return product

    def highlight(self, numbers, value, color):
        return [
            m.animate.set_color(color).scale(1.2)
            for n, m in zip(self.IDS, numbers)
            if n == value
        ]

    def place(self, numbers):
        self.play(
            LaggedStart(*(FadeIn(n, scale=0.5) for n in numbers), lag_ratio=0.25),
            run_time=2,
        )
        self.wait(0.3)

    def show_product(self, chosen):
        product = self.build_product(chosen)
        self.play(Write(product, lag_ratio=0), run_time=0.4)
        return product

    def show_common(self, numbers):
        counts = Counter(self.IDS)
        top = sorted(counts, key=lambda n: (counts[n], n), reverse=True)[:3]

        for value, color in zip(top, HIGHLIGHTS):
            self.play(*self.highlight(numbers, value, color), run_time=0.5)
            self.wait(0.1)
        self.wait(0.2)
        product = self.show_product(top)
        self.wait(0.8)
        return product

    def show_rare(self, numbers):
        counts = Counter(self.IDS)
        bottom = sorted(counts, key=lambda n: (counts[n], -n))[:3]

        self.play(
            *(
                animation
                for value, color in zip(bottom, HIGHLIGHTS)
                for animation in self.highlight(numbers, value, color)
            ),
            run_time=0.5,
        )
        self.wait(0.3)
        self.show_product(bottom)
        self.wait(0.7)

    def construct(self):
        self.camera.background_color = BACKGROUND
        numbers = self.build_numbers()
        plain = numbers.copy()

        self.place(numbers)
        product = self.show_common(numbers)
        self.play(FadeOut(product), Transform(numbers, plain), run_time=0.4)
        self.wait(0.3)
        self.show_rare(numbers)
