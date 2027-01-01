from math import isqrt

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_8(Scene):
    SEED = "abcde"
    START = 60
    LENGTH = 8
    BIG_START = 100_000_000_000_000 + START
    MARGIN = 1.2
    LETTERS_Y = -0.5
    PASSWORD_Y = -3.1
    HEADER_TOP = 3.2
    SKIPPED = 500
    WINDOW = 25
    BLUR_LAYERS = 12
    START_COLOR = HIGHLIGHTS[1]
    LENGTH_COLOR = HIGHLIGHTS[2]

    # Lengths of the transitions, in frames.
    FADE = 12
    LIGHT = 6
    COPY = 21
    LIFT = 9
    REVEAL = 15

    # Markers on the day 8 audio in Resolve, in frames from its first cut (02:04:27:19).
    SEED_AT = 86
    # Each step: light up the letters, copy them to the back, turn them white again.
    STEPS_AT = ((124, 139, 196), (216, 231, None), (344, 359, 408))
    LIFT_AT = 308  # the letters of step 2, back to white before step 3
    LOWER_AT = 333
    SCROLL_AT = 423
    SCROLL_END = 456
    INPUT_AT = 490
    START_AT = 517
    LENGTH_AT = 538
    PASSWORD_AT = 565
    CLEAR_AT = 629
    BIG_START_AT = 678  # fully written before the scroll starts
    BIG_SCROLL_AT = 700
    BIG_SCROLL_END = 750
    END_AT = 808

    # Frames so far. Not self.time: it drifts when Manim reuses cached parts.
    frame = 0

    def hold_to(self, frame):
        frames = frame - self.frame
        if frames < 0:
            raise ValueError(f"The previous transition ends {-frames} frames after frame {frame}")
        if frames:
            # Manim rounds waits down to whole frames; the half frame keeps the count exact.
            self.wait((frames + 0.5) / config.frame_rate, frozen_frame=True)
            self.frame = frame

    def play_at(self, frame, frames, *animations):
        self.hold_to(frame)
        self.play(*animations, run_time=(frames - 0.5) / config.frame_rate)
        self.frame += frames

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
        # Letters that were not on screen yet fade in while the scroll picks up speed.
        self.fade_in = min(1, self.fade_in + dt * config.frame_rate / self.FADE)
        tape.submobjects = [
            self.glyph(index, scroll - spread * layer / layers).set_opacity(
                opacity * (1 if index in self.letters else self.fade_in)
            )
            for layer in range(layers)
            for index in self.visible(scroll)
        ]

    def move_to_start(self, start, frame, end):
        tape = VGroup()
        self.last_scroll = self.scroll.get_value()
        self.fade_in = 0
        self.hold_to(frame)
        tape.add_updater(self.roll)
        self.remove(*self.letters.values())
        self.add(tape)
        target = self.left + (start - 1 + (self.LENGTH - 1) / 2) * self.pitch
        self.play_at(frame, end - frame, self.scroll.animate.set_value(target))
        self.remove(tape)
        self.letters = {n: self.glyph(n, target) for n in self.visible(target)}
        self.add(*self.letters.values())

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

    def step_label(self, step):
        label = Text(f"step {step}", font=FONT, weight=WEIGHT, font_size=48, color=WHITE)
        label[:4].set_color(MUTED)
        label.shift(RIGHT * (self.left - label.get_left()[0]))
        label.shift(UP * (self.LETTERS_Y + 1.3 - label[2].get_bottom()[1]))
        return VGroup(label[:4], label[4:])

    def extend(self, step, size, light, copy, settle):
        sources = [self.letters[n] for n in range(step - 1, 2 * step - 1)]
        label = self.step_label(step)
        if self.label is None:
            self.label = label
            change = [FadeIn(label)]
        else:
            change = [FadeOut(self.label[1]), FadeIn(label[1])]
            self.label = VGroup(self.label[0], label[1])
        self.play_at(
            light, self.LIGHT, *change, *(m.animate.set_color(HIGHLIGHTS[0]) for m in sources)
        )

        targets = [self.glyph(size + n).set_color(HIGHLIGHTS[0]) for n in range(step)]
        self.play_at(
            copy,
            self.COPY,
            *(
                TransformFromCopy(m, target, path_arc=PI / 2)
                for m, target in zip(sources, reversed(targets))
            ),
        )
        self.letters.update({size + n: target for n, target in enumerate(targets)})
        if settle is not None:
            self.play_at(
                settle, self.LIGHT, *(m.animate.set_color(WHITE) for m in sources + targets)
            )
        return sources, targets

    def lift(self, sources, targets):
        letters = sources + targets
        up = UP * 0.25
        self.play_at(self.LIFT_AT, self.LIFT, *(m.animate.shift(up) for m in letters))
        self.play_at(
            self.LOWER_AT, self.LIFT, *(m.animate.shift(-up).set_color(WHITE) for m in letters)
        )

    def marker(self, chosen):
        left, right = chosen[0].get_left()[0], chosen[-1].get_right()[0]
        style = dict(color=self.LENGTH_COLOR, stroke_width=6)
        arrow = DoubleArrow(RIGHT * left, RIGHT * right, buff=0, tip_length=0.2, **style)
        ends = [Line(DOWN * 0.18, UP * 0.18, **style).set_x(x) for x in (left, right)]
        return VGroup(arrow, *ends).set_y(self.LETTERS_Y - 0.75)

    def location(self, start, start_value, length_value):
        # The transitions for the start, the length and the password, to play apart or together.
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
        marker = self.marker(chosen)
        length = length_value.copy().set_color(self.LENGTH_COLOR).scale(0.9)
        length.next_to(marker, DOWN, buff=0.12)

        text = "password:" + "".join(self.tape_letter(start - 1 + n) for n in range(self.LENGTH))
        answer = Text(text, font=FONT, weight=WEIGHT, font_size=56, color=HIGHLIGHTS[0])
        answer[:9].set_color(MUTED)
        answer[9:].shift(RIGHT * 0.45)
        answer.set_x(0).shift(UP * (self.PASSWORD_Y - answer[1].get_bottom()[1]))

        show_start = [TransformFromCopy(start_value, position), GrowArrow(arrow)]
        show_length = [
            GrowFromEdge(marker, LEFT),
            FadeIn(length),
            *(m.animate.set_color(HIGHLIGHTS[0]) for m in chosen),
        ]
        show_password = [
            FadeIn(answer[:9]),
            *(TransformFromCopy(m, target) for m, target in zip(chosen, answer[9:])),
        ]
        shown = VGroup(answer, arrow, position, marker, length)
        return chosen, shown, show_start, show_length, show_password

    def color_start(self, value):
        return value.animate.set_color(self.START_COLOR)

    def color_length(self, value):
        return value.animate.set_color(self.LENGTH_COLOR)

    def reveal(self, start, start_value, length_value):
        chosen, shown, *steps = self.location(start, start_value, length_value)
        show_start, show_length, show_password = steps
        self.play_at(self.START_AT, self.FADE, self.color_start(start_value), *show_start)
        self.play_at(self.LENGTH_AT, self.FADE, self.color_length(length_value), *show_length)
        self.play_at(self.PASSWORD_AT, self.REVEAL, *show_password)
        return chosen, shown

    def reveal_together(self, start, start_value, length_value):
        self.play_at(
            self.BIG_SCROLL_END,
            self.LIGHT,
            self.color_start(start_value),
            self.color_length(length_value),
        )
        _, _, *steps = self.location(start, start_value, length_value)
        self.play_at(self.frame, self.REVEAL, *(shown for step in steps for shown in step))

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
        self.play_at(self.SEED_AT, self.FADE, FadeIn(*self.letters.values()))
        self.label = None
        for step, cues in enumerate(self.STEPS_AT, start=1):
            copied = self.extend(step, size, *cues)
            size += step
            if step == 2:
                self.lift(*copied)
        self.play_at(self.frame, self.LIGHT, FadeOut(self.label))
        self.move_to_start(self.START, self.SCROLL_AT, self.SCROLL_END)

        fields = [
            self.field("seed", self.SEED, 0),
            self.field("password start", self.START, 1),
            self.field("password length", self.LENGTH, 2),
        ]
        self.play_at(self.INPUT_AT, self.FADE, FadeIn(*fields))
        chosen, shown = self.reveal(self.START, fields[1][1], fields[2][1])

        self.play_at(
            self.CLEAR_AT,
            self.FADE,
            FadeOut(shown),
            *(value.animate.set_color(WHITE) for value in (fields[1][1], fields[2][1])),
            *(m.animate.set_color(WHITE) for m in chosen),
        )
        big = self.field("password start", self.BIG_START, 1)
        self.play_at(self.BIG_START_AT, self.LIGHT, FadeOut(fields[1][1]))
        self.play_at(self.frame, self.REVEAL, Write(big[1]))
        start = self.START + self.SKIPPED
        self.move_to_start(start, self.BIG_SCROLL_AT, self.BIG_SCROLL_END)
        self.reveal_together(start, big[1], fields[2][1])
        self.hold_to(self.END_AT)
