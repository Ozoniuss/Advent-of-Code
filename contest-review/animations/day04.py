from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RED_ARROW, WEIGHT


class day_4(Scene):
    BARCODE = "??bg?v??"
    PROGRAM = "bvbg"
    TOO_SHORT = "grb"
    READABLE = "rgbrgbrgbr"
    READABLE_PROGRAM = "rgb"
    EXTRA = 3
    LETTERS_X = -3.0
    BARCODE_Y = 0.8
    PROGRAM_Y = -1.1

    def row(self, name, letters, y):
        text = Text("b" + letters, font=FONT, weight=WEIGHT, font_size=84, color=WHITE)
        baseline = text[0].get_bottom()[1]
        text.shift(RIGHT * (self.LETTERS_X - text[0].get_left()[0]) + UP * (y - baseline))
        label = Text(name, font=FONT, weight=WEIGHT, font_size=32, color=MUTED)
        label.shift(UP * (y - label[0].get_bottom()[1]))
        label.set_x(self.LETTERS_X, direction=RIGHT)
        return label, text[1:]

    def new_program(self, pattern):
        self.size = len(pattern)
        total = len(self.barcode) + self.EXTRA
        letters = (pattern * total)[:total]
        label, self.program = self.row("instructions:", letters, self.PROGRAM_Y)
        self.program.set_color(HIGHLIGHTS[0])
        self.place_fade()
        return label

    def place_fade(self):
        pitch = (self.program[self.size].get_x() - self.program[0].get_x()) / self.size
        middle = self.program[len(self.barcode)].get_x()
        fade = Rectangle(width=pitch * (self.EXTRA + 0.2), height=5, stroke_width=0)
        fade.set_fill([BACKGROUND, BACKGROUND], opacity=[0, 1]).set_sheen_direction(RIGHT)
        fade.move_to(RIGHT * (middle - pitch / 2) + UP * self.PROGRAM_Y, aligned_edge=LEFT)
        self.remove(self.cover)
        self.cover = fade.set_z_index(1)
        self.add(self.cover)

    def fill(self, *others):
        gaps = [n for n, char in enumerate(self.BARCODE) if char == "?"]
        letters = [self.program[n].copy().shift(self.up) for n in gaps]
        self.play(
            *(FadeOut(self.barcode[n], run_time=0.3) for n in gaps),
            *(TransformFromCopy(self.program[n], m) for n, m in zip(gaps, letters)),
            *others,
            run_time=0.7,
        )
        self.gaps += gaps
        self.filled += letters

    def extend(self):
        copies = []
        for start in range(self.size, len(self.program), self.size):
            copy = self.program[start : start + self.size]
            copies.append(TransformFromCopy(self.program[: len(copy)], copy, path_arc=PI / 3))
        self.play(*copies, run_time=0.7)
        self.wait(0.4)

    def erase(self):
        self.play(
            FadeOut(*self.program, *self.filled),
            FadeIn(*(self.barcode[n] for n in self.gaps)),
            run_time=0.2,
        )
        self.gaps, self.filled = [], []
        self.wait(0.2)

    def mismatch(self, n):
        middle = (self.barcode[n].get_bottom()[1] + self.program[n].get_top()[1]) / 2
        cross = Cross(Square(0.4), stroke_color=RED_ARROW, stroke_width=10)
        cross.move_to(RIGHT * self.barcode[n].get_x() + UP * middle)
        return [
            self.barcode[n].animate.set_color(RED_ARROW),
            self.program[n].animate.set_color(RED_ARROW),
            Create(cross),
        ]

    def construct(self):
        self.camera.background_color = BACKGROUND

        barcode_label, self.barcode = self.row("barcode:", self.BARCODE, self.BARCODE_Y)
        self.cover = VMobject()
        program_label = self.new_program(self.PROGRAM)
        self.gaps, self.filled = [], []
        self.up = UP * (self.BARCODE_Y - self.PROGRAM_Y)

        for char, mark in zip(self.BARCODE, self.barcode):
            if char == "?":
                mark.set_color(MUTED)
        self.program.set_color(HIGHLIGHTS[0])

        self.play(FadeIn(barcode_label, self.barcode), run_time=0.5)
        self.wait(0.5)
        self.play(FadeIn(program_label), Write(self.program[: self.size]), run_time=0.6)
        self.wait(0.4)
        self.extend()
        self.fill()
        self.wait(1)

        self.erase()
        self.new_program(self.TOO_SHORT)
        self.play(Write(self.program[: self.size]), run_time=0.5)
        self.wait(0.3)
        self.extend()
        wrong = next(
            n
            for n, char in enumerate(self.BARCODE)
            if char not in ("?", self.TOO_SHORT[n % self.size])
        )
        self.fill(*self.mismatch(wrong))
        self.wait(1.2)

        kept = [barcode_label, program_label, self.cover]
        old = [m for m in self.mobjects if m not in kept]
        self.barcode = self.row("barcode:", self.READABLE, self.BARCODE_Y)[1]
        self.barcode.set_z_index(2)
        self.play(FadeOut(*old), FadeIn(self.barcode), run_time=0.2)
        self.wait(0.5)

        self.new_program(self.READABLE_PROGRAM)
        self.play(Write(self.program[: self.size]), run_time=0.5)
        self.wait(0.3)
        self.extend()
        matching = self.program[: len(self.barcode)]
        self.play(
            FadeOut(self.barcode),
            TransformFromCopy(matching, matching.copy().shift(self.up)),
            run_time=0.7,
        )
        self.wait(1)
