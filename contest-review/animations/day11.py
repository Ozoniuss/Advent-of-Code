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
    TARGET = 2026
    SEARCH = range(-20000, 20001)

    LINE = HIGHLIGHTS[0]

    PROGRAM_X = -0.4
    ROW_GAP = 0.52
    ACC_X = -6.2
    TEXT_SIZE = 27
    CHANGE_TIME = 0.15

    STEPS = 3
    HIGHLIGHT_TIME = 0.15
    HOLD = 0.2
    FIRST_HIGHLIGHT_TIME = 0.3
    FIRST_HOLD = 0.5
    PULSE = 1.2
    PULSE_TIME = 0.6

    COLUMNS = 5
    ACC_ROW = 10
    MOVE_TIME = 0.5
    FLASH_TIME = 0.35
    FLASH_LAG = 0.2
    LIST_TIME = 0.4

    def text(self, content, size, color=WHITE):
        return Text(content, font=FONT, weight=WEIGHT, font_size=size, color=color)

    def accumulator(self, value, color=WHITE):
        label = self.text(f"acc = {value}", 48, color)
        label.shift(RIGHT * (self.ACC_X - label[0].get_left()[0]) - UP * label[0].get_y())
        prefix = len("acc=")
        label[:prefix].set_color(MUTED)
        return VGroup(label[:prefix], label[prefix:])

    def execute(self, line, acc):
        expression, _, condition = line.removeprefix("acc = ").partition(" if ")
        if condition:
            left, comparison, limit = condition.split()
            assert left == "acc"
            if not (acc < int(limit) if comparison == "<" else acc > int(limit)):
                return acc
        left, operator, right = expression.split()
        left, right = (acc if term == "acc" else int(term) for term in (left, right))
        return left + right if operator == "+" else left - right

    def run(self, acc):
        for line in self.PROGRAM.splitlines():
            acc = self.execute(line, acc)
        return acc

    def program_rows(self):
        lines = self.PROGRAM.splitlines()
        rows = []
        for n, line in enumerate(lines):
            y = ((len(lines) - 1) / 2 - n) * self.ROW_GAP
            row = self.text(line, self.TEXT_SIZE)
            row.shift(UP * (y - row[0].get_y())).set_x(self.PROGRAM_X, direction=LEFT)
            rows.append(row)
        return rows

    def sweep(self, rows, start):
        def flash(row, alpha):
            color = start if alpha < 0.5 else MUTED
            row.set_color(
                interpolate_color(
                    ManimColor(color), ManimColor(self.LINE), there_and_back(alpha)
                )
            )

        return LaggedStart(
            *(UpdateFromAlphaFunc(row, flash, rate_func=linear) for row in rows),
            lag_ratio=self.FLASH_LAG,
            run_time=self.FLASH_TIME * (1 + self.FLASH_LAG * (len(rows) - 1)),
        )

    def part_1(self):
        lines = self.PROGRAM.splitlines()
        rows = self.program_rows()
        acc = self.START
        label, value = self.accumulator(acc)
        self.play(FadeIn(*rows, label, value), run_time=0.5)
        self.wait(0.5)

        explained = False
        previous = None
        for line, row in zip(lines[: self.STEPS], rows):
            explain = " if " in line and not explained
            settle = [previous.animate.set_color(MUTED)] if previous else []
            settle.append(value.animate.set_color(WHITE))
            self.play(
                row.animate.set_color(self.LINE),
                *settle,
                run_time=self.FIRST_HIGHLIGHT_TIME if explain else self.HIGHLIGHT_TIME,
            )
            if explain:
                explained = True
                self.wait(self.FIRST_HOLD)
                condition = "if" + line.partition(" if ")[2].replace(" ", "")
                self.play(
                    row[-len(condition):].animate.scale(self.PULSE, about_edge=LEFT),
                    rate_func=there_and_back,
                    run_time=self.PULSE_TIME,
                )
                self.wait(self.HOLD)

            result = self.execute(line, acc)
            if result != acc:
                acc = result
                changed = self.accumulator(acc, self.LINE)[1]
                self.play(FadeOut(value), FadeIn(changed), run_time=self.CHANGE_TIME)
                value = changed
            else:
                self.wait(self.CHANGE_TIME)
            self.wait(self.FIRST_HOLD if explain else self.HOLD)
            previous = row

        self.play(
            previous.animate(run_time=self.HIGHLIGHT_TIME).set_color(MUTED),
            value.animate(run_time=self.HIGHLIGHT_TIME).set_color(WHITE),
            self.sweep(rows[self.STEPS :], WHITE),
        )
        result = self.accumulator(self.run(self.START), self.LINE)[1]
        self.play(FadeOut(value), FadeIn(result), run_time=self.CHANGE_TIME)
        value = result
        self.wait(1)
        return rows, label, value

    def possible_values(self, rows, acc):
        values = [str(start) for start in self.SEARCH if self.run(start) == self.TARGET]
        assert len(values) % self.COLUMNS == 0
        table = VGroup(
            *(
                self.text(" ".join(values[i : i + self.COLUMNS]), self.TEXT_SIZE, self.LINE)
                for i in range(0, len(values), self.COLUMNS)
            )
        )
        for line in table:
            line.scale(acc.width / line.width)
        for line, row in zip(table, rows):
            line.shift(UP * (row[0].get_bottom()[1] - line[0].get_bottom()[1]))
            line.set_x(self.ACC_X, direction=LEFT)
        return table

    def part_2(self, rows, label, value):
        lower = UP * rows[self.ACC_ROW][0].get_y()
        self.play(VGroup(label, value).animate.shift(lower), run_time=self.MOVE_TIME)
        target = self.accumulator(self.TARGET, self.LINE).shift(lower)
        self.play(FadeOut(value), FadeIn(target[1]), run_time=self.CHANGE_TIME)
        self.wait(0.5)

        self.play(self.sweep(rows[::-1], MUTED))
        self.play(FadeIn(self.possible_values(rows, target)), run_time=self.LIST_TIME)
        self.wait(1.5)

    def construct(self):
        self.camera.background_color = BACKGROUND
        self.part_2(*self.part_1())
