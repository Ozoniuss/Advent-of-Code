from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RAINBOW, RED_ARROW, WEIGHT
from day02 import day_2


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
    # Where the leftover letters of the sad face go: they turn into these question marks.
    TURN_INTO_GAPS = {"y": 0, "o": 1, "r": 6}
    BARCODES = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    INSTRUCTIONS = ["rgb", "vr", "ovyvo", "bvbg", "b", "r"]
    MERGED_INSTRUCTIONS = "rgbrgbrgbrvrvovyvoovybvbgbvbg"
    LIST_SIZE = 68
    LIST_PITCH = 1.05
    LIST_GAP = 1.4  # between the instructions and the barcodes
    PAIR_PITCH = 1.0  # between the merged barcode and its instructions
    MARGIN = 0.7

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

    def mute_gaps(self, chars, letters):
        for char, letter in zip(chars, letters):
            if char == "?":
                letter.set_color(MUTED)

    def sad_face(self):
        shapes = Text(day_2.COLORS, font=FONT, weight=WEIGHT, font_size=72, color=WHITE)
        poses = [np.array(day_2.SAD_FACE[char], dtype=float) for char in day_2.COLORS]

        def put(letter, shape, pose):
            x, y, angle, width, height = pose
            letter.become(shape)
            letter.stretch(width, 0).stretch(height, 1).move_to([x, y, 0])
            letter.rotate(angle * DEGREES)

        face = shapes.copy()
        for letter, shape, pose, color in zip(face, shapes, poses, RAINBOW):
            put(letter, shape, pose)
            letter.set_color(color)
        self.wait(0.3)
        self.play(FadeIn(face), run_time=0.5)
        self.wait(0.8)
        self.play(face.animate.set_color(WHITE), run_time=0.3)
        self.wait(0.1)

        slots = [self.TURN_INTO_GAPS.get(c, self.BARCODE.find(c)) for c in day_2.COLORS]
        final = self.barcode.copy()
        marks = VGroup(*(final[n].copy() for n in slots))
        moving = VGroup(face, marks)

        def update(_, alpha):
            for i, (char, n) in enumerate(zip(day_2.COLORS, slots)):
                scale = final[n].height / shapes[i].height if char in self.BARCODE else 1
                end = np.array([*final[n].get_center()[:2], 0, scale, scale])
                pose = interpolate(poses[i], end, alpha)
                put(face[i], shapes[i], pose)
                marks[i].become(final[n]).move_to([*pose[:2], 0])
                turned = 0 if char in self.BARCODE else smooth(np.clip(2 * alpha - 0.7, 0, 1))
                face[i].set_opacity(1 - turned)
                marks[i].set_opacity(turned)

        rest = [self.barcode[n] for n in range(len(self.BARCODE)) if n not in slots]
        self.play(
            UpdateFromAlphaFunc(moving, update, rate_func=smooth),
            FadeIn(*rest, rate_func=squish_rate_func(smooth, 0.5, 1)),
            run_time=0.9,
        )
        self.remove(moving, face, marks, *rest)
        self.add(self.barcode)

    def line(self, chars, y):
        # The b in front gives every line the same left edge and baseline.
        text = Text("b" + chars, font=FONT, weight=WEIGHT, font_size=self.LIST_SIZE, color=WHITE)
        text.shift(UP * (y - text[0].get_bottom()[1]) - RIGHT * text[0].get_left()[0])
        self.mute_gaps(chars, text[1:])
        return text[1:]

    def sweep_in(self, rows, run_time):
        # One continuous wave: every letter starts a bit after its left and upper neighbors.
        delays = [(i + 0.35 * j, m) for i, row in enumerate(rows) for j, m in enumerate(row)]
        length = 2.5
        total = max(delay for delay, _ in delays) + length

        def update(_, alpha):
            for delay, letter in delays:
                letter.set_opacity(smooth(np.clip((alpha * total - delay) / length, 0, 1)))

        self.play(UpdateFromAlphaFunc(rows, update, rate_func=linear), run_time=run_time)

    def merge_barcodes(self):
        def stack(words):
            middle = (len(words) - 1) / 2
            return VGroup(*(
                self.line(word, (middle - i) * self.LIST_PITCH) for i, word in enumerate(words)
            ))

        rows, answers = stack(self.BARCODES), stack(self.INSTRUCTIONS)
        answers.set_color(HIGHLIGHTS[0])
        # Both stacks move by the same height, so each answer stays level with its barcode.
        drop = DOWN * rows.get_y()
        rows.shift(drop).set_x(0)
        answers.shift(drop)
        self.sweep_in(rows, run_time=1.4)
        self.wait(0.6)

        width = answers.width + self.LIST_GAP + rows.width
        answers.set_x(-width / 2, direction=LEFT)
        self.play(rows.animate.set_x(width / 2, direction=RIGHT), run_time=0.6)
        self.sweep_in(answers, run_time=1.2)
        self.wait(1.5)

        merged = self.line("".join(self.BARCODES), 0)
        shrink = (config.frame_width - 2 * self.MARGIN) / merged.width
        merged.scale(shrink).move_to(ORIGIN)
        letters = [letter for row in rows for letter in row]
        originals = [m.copy() for m in letters]
        starts = [m.get_center() for m in letters]
        ends = [m.get_center() for m in merged]

        def join(_, alpha):
            # Sideways first, then together, so the barcodes never overlap.
            across = smooth(np.clip(alpha / 0.7, 0, 1))
            closer = smooth(np.clip((alpha - 0.3) / 0.7, 0, 1))
            for letter, original, start, end in zip(letters, originals, starts, ends):
                letter.become(original).scale(interpolate(1, shrink, across))
                letter.move_to(start + (end - start) * np.array([across, closer, 0]))

        self.play(
            FadeOut(answers, run_time=0.2),
            UpdateFromAlphaFunc(rows, join, rate_func=linear, run_time=0.6),
        )
        self.remove(rows)
        self.add(merged)
        self.wait(0.6)

        instructions = self.line(self.MERGED_INSTRUCTIONS, 0).scale(shrink)
        instructions.set_color(HIGHLIGHTS[0])
        instructions.shift(merged[2].get_center() - instructions[2].get_center())
        instructions.shift(DOWN * self.PAIR_PITCH / 2)
        self.play(merged.animate.shift(UP * self.PAIR_PITCH / 2), run_time=0.4)
        self.play(FadeIn(instructions), run_time=0.5)
        self.wait(2)

    def construct(self):
        self.camera.background_color = BACKGROUND

        barcode_label, self.barcode = self.row("barcode:", self.BARCODE, self.BARCODE_Y)
        self.cover = VMobject()
        program_label = self.new_program(self.PROGRAM)
        self.gaps, self.filled = [], []
        self.up = UP * (self.BARCODE_Y - self.PROGRAM_Y)

        self.mute_gaps(self.BARCODE, self.barcode)
        self.program.set_color(HIGHLIGHTS[0])

        self.sad_face()
        self.wait(0.2)
        self.play(Write(barcode_label), run_time=0.5)
        self.wait(0.2)
        gaps = [mark for char, mark in zip(self.BARCODE, self.barcode) if char == "?"]
        self.play(*(mark.animate.scale(1.4) for mark in gaps), run_time=0.3)
        self.wait(0.3)
        self.play(*(mark.animate.scale(1 / 1.4) for mark in gaps), run_time=0.3)
        self.wait(0.4)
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

        self.play(FadeOut(*(m for m in self.mobjects if m is not self.cover)), run_time=0.3)
        self.remove(self.cover)
        self.wait(0.1)
        self.merge_barcodes()
