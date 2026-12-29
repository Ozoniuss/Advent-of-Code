from math import isqrt

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_8(Scene):
    SEED = "abcde"
    START = 60
    LENGTH = 8
    BIG_START = 100_000_000_000_000 + START
    STEPS = 3
    MARGIN = 1.2
    LETTERS_Y = -0.5
    PASSWORD_Y = -3.1
    HEADER_TOP = 3.2
    SKIPPED = 500
    WINDOW = 25
    BLUR_LAYERS = 12
    START_COLOR = HIGHLIGHTS[1]
    LENGTH_COLOR = HIGHLIGHTS[2]

    def letter_at(self, index):
        size = len(self.SEED)
        while index >= size:
            step = (isqrt(8 * (index - size) + 1) - 1) // 2
            end = (step + 1) * (step + 2) // 2 + size - 1
            index = step + end - index
        return self.SEED[index]

    def tape_letter(self, index):
        big = self.START + self.SKIPPED
        if index >= big - self.WINDOW:
            index += self.BIG_START - big
        return self.letter_at(index)

    def glyph(self, index, scroll=0):
        x = self.left + index * self.pitch - scroll
        return self.glyphs[self.tape_letter(index)].copy().shift(RIGHT * x)

    def visible(self, scroll):
        edge = config.frame_width / 2 + self.pitch
        first = max(0, int((scroll - edge - self.left) / self.pitch))
        last = int((scroll + edge - self.left) / self.pitch)
        return range(first, last + 1)

    def roll(self, tape, dt):
        scroll = self.scroll.get_value()
        spread = min(abs(scroll - self.last_scroll) / 2, 2 * self.pitch)
        self.last_scroll = scroll
        layers = self.BLUR_LAYERS if spread > 0.03 else 1
        opacity = 1 - 0.03 ** (1 / layers) if layers > 1 else 1
        tape.submobjects = [
            self.glyph(index, scroll - spread * layer / layers).set_opacity(opacity)
            for layer in range(layers)
            for index in self.visible(scroll)
        ]

    def move_to_start(self, start, run_time):
        tape = VGroup()
        self.last_scroll = self.scroll.get_value()
        tape.add_updater(self.roll)
        self.remove(*self.letters.values())
        self.add(tape)
        target = self.left + (start - 1 + (self.LENGTH - 1) / 2) * self.pitch
        self.play(self.scroll.animate.set_value(target), run_time=run_time)
        self.remove(tape)
        self.letters = {n: self.glyph(n, target) for n in self.visible(target)}
        self.add(*self.letters.values())
        self.wait(0.3)

    def fade(self):
        style = dict(height=1.5, stroke_width=0)
        cover = dict(color=[BACKGROUND, BACKGROUND])
        left = Rectangle(width=self.MARGIN - 0.1, **style).set_fill(**cover, opacity=[1, 0])
        left.set_sheen_direction(RIGHT).to_edge(LEFT, buff=0)
        right = Rectangle(width=2, **style).set_fill(**cover, opacity=[0, 1])
        right.set_sheen_direction(RIGHT).to_edge(RIGHT, buff=0)
        return VGroup(left, right).set_y(self.LETTERS_Y).set_z_index(1)

    def field(self, name, value, row, color=WHITE):
        text = Text(f"{name}: {value}", font=FONT, weight=WEIGHT, font_size=40, color=color)
        label = len(name.replace(" ", "")) + 1
        text[:label].set_color(MUTED)
        text.shift(RIGHT * (self.left - text.get_left()[0]))
        text.shift(UP * (self.HEADER_TOP - row * 0.65 - text[label - 1].get_bottom()[1]))
        return VGroup(text[:label], text[label:])

    def extend(self, step, size):
        copied = range(step - 1, 2 * step - 1)
        sources = [self.letters[n] for n in copied]
        label = Text(f"step {step}", font=FONT, weight=WEIGHT, font_size=48, color=WHITE)
        label[:4].set_color(MUTED)
        label.shift(RIGHT * (self.left - label.get_left()[0]))
        label.shift(UP * (self.LETTERS_Y + 1.3 - label[2].get_bottom()[1]))
        self.play(
            FadeIn(label),
            *(m.animate.set_color(HIGHLIGHTS[0]) for m in sources),
            run_time=0.2,
        )
        self.wait(0.3)
        targets = [self.glyph(size + n).set_color(HIGHLIGHTS[0]) for n in range(step)]
        self.play(
            *(
                TransformFromCopy(m, target, path_arc=PI / 2)
                for m, target in zip(sources, reversed(targets))
            ),
            run_time=0.5,
        )
        self.letters.update({size + n: target for n, target in enumerate(targets)})
        self.wait(0.1)
        self.play(
            FadeOut(label),
            *(m.animate.set_color(WHITE) for m in sources + targets),
            run_time=0.2,
        )

    def marker(self, chosen):
        left, right = chosen[0].get_left()[0], chosen[-1].get_right()[0]
        style = dict(color=self.LENGTH_COLOR, stroke_width=6)
        arrow = DoubleArrow(RIGHT * left, RIGHT * right, buff=0, tip_length=0.2, **style)
        ends = [Line(DOWN * 0.18, UP * 0.18, **style).set_x(x) for x in (left, right)]
        return VGroup(arrow, *ends).set_y(self.LETTERS_Y - 0.75)

    def reveal(self, start, start_value, length_value):
        chosen = [self.letters[start - 1 + n] for n in range(self.LENGTH)]

        x = RIGHT * chosen[0].get_x()
        arrow = Arrow(
            x + UP * (self.LETTERS_Y + 1.3),
            x + UP * (self.LETTERS_Y + 0.45),
            buff=0,
            color=self.START_COLOR,
            stroke_width=8,
        )
        position = start_value.copy().set_color(self.START_COLOR).scale(0.9)
        position.next_to(arrow, UP, buff=0.12)
        self.play(
            start_value.animate.set_color(self.START_COLOR),
            TransformFromCopy(start_value, position),
            GrowArrow(arrow),
            run_time=0.4,
        )
        self.wait(0.3)

        marker = self.marker(chosen)
        length = length_value.copy().set_color(self.LENGTH_COLOR).scale(0.9)
        length.next_to(marker, DOWN, buff=0.12)
        self.play(
            length_value.animate.set_color(self.LENGTH_COLOR),
            GrowFromEdge(marker, LEFT),
            FadeIn(length),
            *(m.animate.set_color(HIGHLIGHTS[0]) for m in chosen),
            run_time=0.4,
        )
        self.wait(0.4)

        text = "password:" + "".join(self.tape_letter(start - 1 + n) for n in range(self.LENGTH))
        answer = Text(text, font=FONT, weight=WEIGHT, font_size=56, color=HIGHLIGHTS[0])
        answer[:9].set_color(MUTED)
        answer[9:].shift(RIGHT * 0.45)
        answer.set_x(0).shift(UP * (self.PASSWORD_Y - answer[1].get_bottom()[1]))
        self.play(
            FadeIn(answer[:9]),
            *(TransformFromCopy(m, target) for m, target in zip(chosen, answer[9:])),
            run_time=0.5,
        )
        return chosen, VGroup(answer, arrow, position, marker, length)

    def construct(self):
        self.camera.background_color = BACKGROUND

        alphabet = Text(self.SEED, font=FONT, weight=WEIGHT, font_size=72, color=WHITE)
        pair = Text("aa", font=FONT, weight=WEIGHT, font_size=72)
        self.pitch = pair[1].get_x() - pair[0].get_x()
        self.left = self.MARGIN - config.frame_width / 2
        alphabet.shift(LEFT * alphabet.get_left()[0] + UP * (self.LETTERS_Y - alphabet[0].get_y()))
        self.glyphs = {
            char: mark.shift(LEFT * n * self.pitch)
            for n, (char, mark) in enumerate(zip(self.SEED, alphabet))
        }
        self.scroll = ValueTracker(0)

        self.add(self.fade())
        size = len(self.SEED)
        self.letters = {n: self.glyph(n) for n in range(size)}
        self.play(FadeIn(*self.letters.values()), run_time=0.4)
        self.wait(0.4)
        for step in range(1, self.STEPS + 1):
            self.extend(step, size)
            size += step

        rest = {n: self.glyph(n) for n in self.visible(0) if n >= size}
        self.play(FadeIn(*rest.values()), run_time=0.3)
        self.letters.update(rest)
        self.move_to_start(self.START, run_time=1.5)

        fields = [
            self.field("seed", self.SEED, 0),
            self.field("password start", self.START, 1),
            self.field("password length", self.LENGTH, 2),
        ]
        self.play(FadeIn(*fields), run_time=0.4)
        self.wait(0.5)
        chosen, shown = self.reveal(self.START, fields[1][1], fields[2][1])
        self.wait(1.2)

        self.play(
            FadeOut(shown, fields[1][1]),
            fields[2][1].animate.set_color(WHITE),
            *(m.animate.set_color(WHITE) for m in chosen),
            run_time=0.2,
        )
        big = self.field("password start", self.BIG_START, 1, color=self.START_COLOR)
        self.play(Write(big[1]), run_time=0.5)
        self.wait(0.4)
        self.move_to_start(self.START + self.SKIPPED, run_time=1.2)
        self.reveal(self.START + self.SKIPPED, big[1], fields[2][1])
        self.wait(1.5)
