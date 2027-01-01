# Both parts in one video.

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_3(Scene):
    GRID = [
        "#..#..#",
        ".......",
        ".......",
        "#..#..#",
        ".......",
        ".......",
        "#..#..#",
    ]
    CELL = 0.9
    GRID_X = -2.7
    TOTAL_X = 2.0

    def squares(self):
        points = [
            (r, c) for r, row in enumerate(self.GRID) for c, char in enumerate(row) if char == "#"
        ]
        straight, tilted = [], []
        for r, c in points:
            for down in range(len(self.GRID)):
                for right in range(1, len(self.GRID)):
                    corners = [
                        (r, c),
                        (r - down, c + right),
                        (r - down + right, c + right + down),
                        (r + right, c + down),
                    ]
                    if all(corner in points for corner in corners):
                        (tilted if down else straight).append(corners)
        straight.sort(key=lambda s: (s[1][1] - s[0][1], s[0]))
        return straight, tilted

    def cell(self, r, c):
        middle = (len(self.GRID) - 1) / 2
        return RIGHT * (self.GRID_X + (c - middle) * self.CELL) + UP * (middle - r) * self.CELL

    def digit(self, color):
        text = Text(f"total: {self.value}", font=FONT, weight=WEIGHT, font_size=60, color=color)
        return text.align_to(self.label, LEFT).align_to(self.label, UP)[6:]

    def highlight(self, corners, color):
        marks = [self.marks[p] for p in corners]
        outline = Polygon(*(m.get_center() for m in marks), color=color, stroke_width=8)
        outline.set_z_index(-1)
        fill = outline.copy().set_stroke(width=0).set_fill(color, opacity=0.12).set_z_index(-2)

        self.play(
            *(m.animate.set_color(color).scale(1.2) for m in marks),
            Create(outline),
            FadeIn(fill),
            run_time=0.3,
        )
        return VGroup(fill, outline), marks

    def count(self, corners, color, hold):
        square = self.highlight(corners, color)
        self.value += 1
        self.remove(self.total, *self.total)
        self.total = self.digit(color)
        self.add(self.total)
        self.play(self.total.animate(rate_func=there_and_back).scale(1.3), run_time=0.2)
        self.wait(hold)
        return square

    def clear_square(self, outline, marks):
        self.play(
            FadeOut(outline),
            *(m.animate.set_color(WHITE).scale(1 / 1.2) for m in marks),
            self.total.animate.set_color(WHITE),
            run_time=0.1,
        )

    def erase_square(self, square, marks, *others):
        fill, outline = square
        self.play(
            Uncreate(outline),  # back along the path it was drawn
            FadeOut(fill),
            *(m.animate.set_color(WHITE).scale(1 / 1.2) for m in marks),
            *others,
            run_time=0.5,
        )

    def construct(self):
        self.camera.background_color = BACKGROUND

        self.marks = {}
        for r, row in enumerate(self.GRID):
            for c, char in enumerate(row):
                mark = Text(char, font=FONT, weight=WEIGHT, font_size=52)
                mark.set_color(WHITE if char == "#" else MUTED).move_to(self.cell(r, c))
                self.marks[r, c] = mark

        self.value = 0
        self.label = Text("total:", font=FONT, weight=WEIGHT, font_size=60, color=MUTED)
        self.label.move_to(RIGHT * self.TOTAL_X, aligned_edge=LEFT)
        self.total = self.digit(WHITE)
        straight, tilted = self.squares()

        self.play(FadeIn(*self.marks.values(), self.label, self.total), run_time=0.6)
        self.wait(0.3)
        *small, biggest = straight
        for corners in small:
            self.clear_square(*self.count(corners, HIGHLIGHTS[0], hold=0.2))
        square = self.count(biggest, HIGHLIGHTS[0], hold=0.2)
        self.erase_square(*square, self.total.animate.set_color(WHITE))

        self.wait(0.8)
        for corners in tilted:
            square = self.count(corners, HIGHLIGHTS[2], hold=1)
            self.erase_square(*square, self.total.animate.set_color(WHITE))

        self.wait(0.3)
        self.play(
            VGroup(*self.marks.values()).animate.shift(LEFT * self.GRID_X),
            FadeOut(self.label, self.total),
            run_time=0.6,
        )
        self.wait(0.2)
        square = self.highlight(biggest, HIGHLIGHTS[0])
        self.wait(1)
        self.erase_square(*square)
        self.wait(0.5)
