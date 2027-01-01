from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_11(Scene):
    PROGRAM = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""
    START = 0
    # The registry after each of the first operations, and after all of them.
    FIRST_RESULTS = (48, 1490, 619)
    RESULT = 2438
    TARGET = 2026
    # Every input that ends as TARGET.
    INPUTS = [
        "412 415 416 421 422",
        "423 424 429 430 433",
        "438 441 442 447 448",
        "449 450 455 456 459",
        "460 463 464 469 470",
        "471 472 477 478 481",
        "486 489 490 495 496",
        "497 498 503 504 507",
    ]

    LINE = HIGHLIGHTS[0]

    PROGRAM_X = -0.4
    ROW_GAP = 0.52
    ACC_X = -6.2
    TEXT_SIZE = 27
    ACC_ROW = 10
    PULSE = 1.12
    ZOOM = 1.1
    # How far the inputs fly towards the target: they are gone before they touch it.
    FLIGHT = 0.7

    # Lengths of the transitions, in frames.
    CHANGE = 6
    FADE = 12
    MOVE = 15
    PULSE_TIME = 24
    FAST_OPERATION = 2
    OPERATION = 4

    # Markers on the day 11 audio in Resolve, in frames from its first cut (02:06:44:16).
    INPUT_AT = 38
    REGISTRY_AT = 125
    PROGRAM_AT = 158
    OPERATIONS_AT = (204, 222, 240)
    REMAINING_AT = 259
    REMAINING_END = 283
    WHITE_AT = 292
    TARGET_AT = 354
    INPUTS_AT = 410
    INPUTS_END = 477
    APPLY_AT = 502
    END_AT = 600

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

    def text(self, content, size, color=WHITE):
        return Text(content, font=FONT, weight=WEIGHT, font_size=size, color=color)

    def accumulator(self, value, color=WHITE):
        label = self.text(f"acc = {value}", 48, color)
        label.shift(RIGHT * (self.ACC_X - label[0].get_left()[0]) - UP * label[0].get_y())
        prefix = len("acc=")
        label[:prefix].set_color(MUTED)
        return VGroup(label[:prefix], label[prefix:])

    def program_rows(self):
        lines = self.PROGRAM.splitlines()
        rows = VGroup()
        for n, line in enumerate(lines):
            y = ((len(lines) - 1) / 2 - n) * self.ROW_GAP
            row = self.text(line, self.TEXT_SIZE)
            row.shift(UP * (y - row[0].get_y())).set_x(self.PROGRAM_X, direction=LEFT)
            rows.add(row)
        return rows

    def sweep(self, rows, count):
        """Highlight the last `count` rows one at a time; a row before them is already lit."""
        first = count - len(rows)

        def advance(_, alpha):
            for n, row in enumerate(rows, first):
                age = alpha * count - n
                if age >= 0:
                    gone = min(1, max(0, age - 1))
                    row.set_color(
                        interpolate_color(ManimColor(self.LINE), ManimColor(MUTED), gone)
                    )

        return UpdateFromAlphaFunc(rows, advance, rate_func=linear)

    def pulse(self, frame, group):
        self.play_at(
            frame,
            self.PULSE_TIME,
            group.animate(rate_func=there_and_back).scale(self.PULSE),
        )

    def table(self, lines, rows, width):
        """The numbers of each line, next to the first rows of the program."""
        numbers = VGroup()
        for content, row in zip(lines, rows):
            line = self.text(content, self.TEXT_SIZE)
            line.scale(width / line.width)
            line.shift(UP * (row[0].get_bottom()[1] - line[0].get_bottom()[1]))
            line.set_x(self.ACC_X, direction=LEFT)
            start = 0
            for number in content.split():
                numbers.add(line[start : start + len(number)])
                start += len(number)
        return numbers

    def part_1(self):
        rows = self.program_rows()
        label, value = self.accumulator(self.START)
        self.play_at(self.INPUT_AT, self.FADE, FadeIn(rows, label, value))
        self.pulse(self.REGISTRY_AT, VGroup(label, value))
        self.pulse(self.PROGRAM_AT, rows)

        for n, (frame, result) in enumerate(zip(self.OPERATIONS_AT, self.FIRST_RESULTS)):
            settle = [rows[n - 1].animate.set_color(MUTED)] if n else []
            self.play_at(
                frame,
                self.CHANGE,
                rows[n].animate.set_color(self.LINE),
                value.animate.set_color(WHITE),
                *settle,
            )
            changed = self.accumulator(result, self.LINE)[1]
            self.play_at(self.frame, self.CHANGE, FadeOut(value), FadeIn(changed))
            value = changed

        done = len(self.OPERATIONS_AT)
        count = len(rows) - done
        self.play_at(
            self.REMAINING_AT,
            count * self.FAST_OPERATION,
            self.sweep(rows[done - 1 :], count),
            value.animate.set_color(WHITE),
        )
        result = self.accumulator(self.RESULT)[1]
        self.play_at(
            self.frame,
            self.REMAINING_END - self.frame,
            rows[-1].animate.set_color(MUTED),
            FadeOut(value),
            FadeIn(result),
        )
        self.play_at(self.WHITE_AT, self.FADE, rows.animate.set_color(WHITE))
        return rows, label, result

    def part_2(self, rows, label, value):
        lower = UP * rows[self.ACC_ROW][0].get_y()
        self.play_at(self.TARGET_AT, self.MOVE, VGroup(label, value).animate.shift(lower))
        target = self.accumulator(self.TARGET).shift(lower)
        self.play_at(self.frame, self.CHANGE, FadeOut(value), FadeIn(target[1]))

        inputs = self.table(self.INPUTS, rows, target.width)

        def appear(_, alpha):
            for n, number in enumerate(inputs):
                number.set_opacity(min(1, max(0, (alpha * (len(inputs) + 1) - n) / 2)))

        self.hold_to(self.INPUTS_AT)
        self.play_at(
            self.INPUTS_AT,
            self.INPUTS_END - self.INPUTS_AT,
            UpdateFromAlphaFunc(inputs, appear, rate_func=linear),
        )

        used = inputs.copy().set_color(MUTED)
        self.play_at(self.APPLY_AT, self.FADE, inputs.animate.scale(self.ZOOM))
        self.play_at(self.frame, len(rows) * self.OPERATION, self.sweep(rows, len(rows)))

        # The white inputs fly into the target, and gray ones appear where they were.
        inputs.set_z_index(1)
        starts = [number.get_center() for number in inputs]
        end = target[1].get_center()

        def fly(_, alpha):
            for number, start in zip(inputs, starts):
                number.move_to(interpolate(start, end, alpha * self.FLIGHT))
                number.set_opacity(1 - alpha)

        self.play_at(
            self.frame,
            self.MOVE,
            rows[-1].animate.set_color(MUTED),
            FadeIn(used, rate_func=rate_functions.ease_in_quad),
            UpdateFromAlphaFunc(inputs, fly, rate_func=rate_functions.ease_in_quad),
        )
        self.remove(inputs)

    def construct(self):
        self.camera.background_color = BACKGROUND
        self.part_2(*self.part_1())
        self.hold_to(self.END_AT)
