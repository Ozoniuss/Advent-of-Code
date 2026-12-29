from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, WEIGHT


class day_5(Scene):
    BUTTONS = ["9", "*9", "/2", "1->9", "oct", "bksp"]
    PRESSES = ["9", "*9", "1->9", "/2", "oct", "bksp", "9"]
    PART_1 = [["9", "oct", "bksp"], ["9", "/2", "9"], ["9", "*9", "1->9"]]
    PART_2 = ["9", "oct", "9", "/2", "*9", "1->9"]
    NUMBER_X = 3.0
    BASELINE = -0.37
    COLUMNS = [-5.1, -2.4]
    ROW_GAP = 1.4
    HIGHLIGHT_TIME = 0.3
    HIGHLIGHT_HOLD = 0.7
    CHANGE_TIME = 0.5
    SETTLE_HOLD = 0.5
    CALCULATOR_SCALE = 0.85
    COLON_X = 0.0
    PER_LINE = 3
    LINE_GAP = 0.9
    QUICK_LIGHT = 0.1
    QUICK_CHANGE = 0.25
    QUICK_HOLD = 0.1
    SEQUENCE_PAUSE = 0.7
    COLORS = {
        "digit": "#818cf8",
        "*": "#fb923c",
        "/": HIGHLIGHTS[0],
        "->": "#4ade80",
        "oct": "#e879f9",
        "bksp": HIGHLIGHTS[2],
    }

    def color(self, button):
        if button in self.COLORS:
            return self.COLORS[button]
        if "->" in button:
            return self.COLORS["->"]
        return self.COLORS.get(button[0], self.COLORS["digit"])

    def result(self, value, button):
        if button == "oct":
            return int(f"{value:o}")
        if button == "bksp":
            return value // 10
        if "->" in button:
            return int(str(value).replace(*button.split("->")))
        if button[0] == "*":
            return value * int(button[1:])
        if button[0] == "/":
            return value // int(button[1:])
        return int(f"{value}{button}")

    def display(self, content, color=WHITE):
        text = Text(f"b{content}", font=FONT, weight=WEIGHT, font_size=80, color=color)
        shown = text[1:]
        up = self.BASELINE - text[0].get_bottom()[1]
        return shown.shift(RIGHT * (self.NUMBER_X - shown.get_x()) + UP * up)

    def highlight(self, token, color, *animations):
        self.play(
            token.animate.set_color(color).scale(1.2), *animations, run_time=self.HIGHLIGHT_TIME
        )
        self.wait(self.HIGHLIGHT_HOLD)

    def unlight(self, token):
        return token.animate(run_time=self.CHANGE_TIME).set_color(WHITE).scale(1 / 1.2)

    def swap(self, old, new, token):
        self.play(
            FadeOut(old, run_time=self.CHANGE_TIME / 2),
            FadeIn(new, run_time=self.CHANGE_TIME),
            self.unlight(token),
        )

    def replace_zero(self, number, new, token, color):
        self.highlight(token, color, number.animate.set_color(color).scale(1.2))
        self.swap(number, new, token)

    def append_digit(self, number, new, token, color):
        self.highlight(token, color)
        self.play(
            *(old.animate.move_to(target) for old, target in zip(number, new)),
            TransformFromCopy(token[1], new[-1], path_arc=0.5 * PI),
            self.unlight(token),
            run_time=0.8,
        )

    def calculate(self, number, new, token, color, value, button):
        before, after = ("base_8(", ")") if button == "oct" else ("", button)
        expression = self.display(f"{before}{value}{after}", color)
        start, end = len(before), len(before) + len(str(value))
        kept = expression[start:end].set_color(WHITE)
        self.highlight(
            token,
            color,
            *(old.animate.move_to(digit) for old, digit in zip(number, kept)),
            FadeIn(expression[:start], expression[end:]),
        )
        self.remove(number, *number)
        self.add(expression)
        self.swap(expression, new, token)

    def erase_last(self, number, new, token, color):
        last, rest = number[-1], number[:-1]
        self.highlight(token, color, last.animate.set_color(color).scale(1.2))
        self.play(
            FadeOut(last, scale=0.3), self.unlight(token), run_time=self.CHANGE_TIME * 0.6
        )
        self.play(
            *(Transform(digit, target.copy()) for digit, target in zip(rest, new)),
            run_time=self.CHANGE_TIME * 0.4,
        )

    def replace_digits(self, number, new, token, color, value, button):
        old_digit = button.split("->")[0]
        places = [n for n, digit in enumerate(str(value)) if digit == old_digit]
        self.highlight(
            token, color, *(number[n].animate.set_color(color).scale(1.2) for n in places)
        )
        self.play(
            *(Transform(digit, target.copy()) for digit, target in zip(number, new)),
            self.unlight(token),
            run_time=self.CHANGE_TIME,
        )

    def press(self, number, value, button, token):
        color = self.color(button)
        new_value = self.result(value, button)
        new = self.display(new_value)
        if button == "bksp":
            self.erase_last(number, new, token, color)
        elif "->" in button:
            self.replace_digits(number, new, token, color, value, button)
        elif button.isdigit() and value:
            self.append_digit(number, new, token, color)
        elif button.isdigit():
            self.replace_zero(number, new, token, color)
        else:
            self.calculate(number, new, token, color, value, button)
        self.remove(number, *number)
        self.add(new)
        self.wait(self.SETTLE_HOLD)
        return new, new_value

    def split(self, letters, buttons):
        tokens = []
        start = 0
        for button in buttons:
            end = start + len(button) + 2
            tokens.append(letters[start:end])
            start = end
        return tokens

    def button_line(self):
        content = " ".join(f"[{b}]" for b in self.BUTTONS)
        line = Text(content, font=FONT, weight=WEIGHT, font_size=48, color=WHITE)
        return dict(zip(self.BUTTONS, self.split(line, self.BUTTONS)))

    def method_line(self, value, buttons, y):
        content = f"{value}: " + " ".join(f"[{b}]" for b in buttons)
        line = Text(content, font=FONT, weight=WEIGHT, font_size=44, color=WHITE)
        colon = len(str(value))
        line.shift(RIGHT * (self.COLON_X - line[colon].get_x()) + UP * (y - line[colon + 1].get_y()))
        return line[:colon], line[colon], self.split(line[colon + 1 :], buttons)

    def build_method(self, buttons, tokens, y, *animations, run_time=0.3):
        slots = []
        for n in range(0, len(buttons), self.PER_LINE):
            line_y = y - n // self.PER_LINE * self.LINE_GAP
            slots += self.method_line(0, buttons[n : n + self.PER_LINE], line_y)[2]
        number, colon, _ = self.method_line(0, buttons[:1], y)
        self.play(FadeIn(number, colon), *animations, run_time=run_time)
        self.wait(0.2)

        value = 0
        for button, slot in zip(buttons, slots):
            token = tokens[button]
            value = self.result(value, button)
            new = self.method_line(value, buttons[:1], y)[0]
            self.play(
                token.animate.set_color(self.color(button)).scale(1.2),
                run_time=self.QUICK_LIGHT,
            )
            self.play(
                TransformFromCopy(token, slot),
                token.animate.set_color(WHITE).scale(1 / 1.2),
                FadeOut(number),
                FadeIn(new),
                run_time=self.QUICK_CHANGE,
            )
            self.wait(self.QUICK_HOLD)
            number = new
        self.wait(self.SEQUENCE_PAUSE)
        return VGroup(number, colon, *slots)

    def construct(self):
        self.camera.background_color = BACKGROUND

        tokens = self.button_line()
        self.play(FadeIn(*tokens.values()), run_time=0.5)
        self.wait(1)

        number, value = self.display(0), 0
        moves = []
        for n, token in enumerate(tokens.values()):
            row, column = divmod(n, len(self.COLUMNS))
            moves.append(
                token.animate.move_to([self.COLUMNS[column], (1 - row) * self.ROW_GAP, 0])
            )
        self.play(*moves, FadeIn(number), run_time=0.7)
        self.wait(0.5)

        for button in self.PRESSES:
            number, value = self.press(number, value, button, tokens[button])
        self.wait(1)

        calculator = VGroup(*tokens.values())
        shrink = calculator.animate.scale(self.CALCULATOR_SCALE, about_edge=LEFT)
        gap = self.ROW_GAP * self.CALCULATOR_SCALE
        methods = []
        for n, buttons in enumerate(self.PART_1):
            animations = [] if n else [shrink, FadeOut(number)]
            methods.append(
                self.build_method(
                    buttons, tokens, (1 - n) * gap, *animations, run_time=0.3 if n else 0.6
                )
            )
        self.wait(0.5)

        self.play(FadeOut(*methods), run_time=0.3)
        self.build_method(self.PART_2, tokens, self.LINE_GAP / 2)
        self.wait(0.8)
