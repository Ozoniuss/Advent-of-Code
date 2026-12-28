from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_5(Scene):
    METHODS = [
        (1, ["9", "oct", "bksp"]),
        (4, ["9", "/2"]),
        (89, ["9", "*9", "1->9"]),
    ]
    COLON_X = -2.8
    ROW_GAP = 1.6
    HIGHLIGHT_TIME = 0.3
    HIGHLIGHT_HOLD = 0.7
    CHANGE_TIME = 0.5
    SETTLE_TIME = 0.3
    SETTLE_HOLD = 0.5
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

    def press(self, value, button):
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

    def text(self, content, y, color=WHITE):
        text = Text(content, font=FONT, weight=WEIGHT, font_size=48, color=color)
        colon = text[content.replace(" ", "").index(":")]
        return text.shift(RIGHT * (self.COLON_X - colon.get_x()) + UP * (y - colon.get_bottom()[1]))

    def number(self, value, y):
        return self.text(f"{value}:", y)[:-1]

    def highlight(self, token, color, *animations):
        self.play(
            token.animate.set_color(color).scale(1.1), *animations, run_time=self.HIGHLIGHT_TIME
        )
        self.wait(self.HIGHLIGHT_HOLD)

    def swap(self, old, new):
        self.play(
            FadeOut(old, run_time=self.CHANGE_TIME / 2), FadeIn(new, run_time=self.CHANGE_TIME)
        )

    def type_digit(self, number, new, token, color):
        self.highlight(token, color, number.animate.set_color(color).scale(1.2))
        self.swap(number, new)

    def calculate(self, number, new, token, color, value, button, y):
        before, after = ("base_8(", ")") if button == "oct" else ("", button)
        expression = self.text(f"{before}{value}{after}:", y, color)[:-1]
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
        self.swap(expression, new)

    def erase_last(self, number, new, token, color):
        last, rest = number[-1], number[:-1]
        self.highlight(token, color, last.animate.set_color(color).scale(1.2))
        self.play(FadeOut(last, scale=0.3), run_time=self.CHANGE_TIME * 0.6)
        if len(rest):
            moves = [Transform(digit, target.copy()) for digit, target in zip(rest, new)]
        else:
            moves = [FadeIn(new)]
        self.play(*moves, run_time=self.CHANGE_TIME * 0.4)

    def replace_digits(self, number, new, token, color, value, button):
        old_digit = button.split("->")[0]
        places = [n for n, digit in enumerate(str(value)) if digit == old_digit]
        self.highlight(
            token, color, *(number[n].animate.set_color(color).scale(1.2) for n in places)
        )
        self.play(
            *(Transform(digit, target.copy()) for digit, target in zip(number, new)),
            run_time=self.CHANGE_TIME,
        )

    def run_method(self, target, buttons, number, colon, tokens, y):
        value = 0
        for button, token in zip(buttons, tokens):
            color = self.color(button)
            new_value = self.press(value, button)
            new = self.number(new_value, y)
            if button == "bksp":
                self.erase_last(number, new, token, color)
            elif "->" in button:
                self.replace_digits(number, new, token, color, value, button)
            elif value:
                self.calculate(number, new, token, color, value, button, y)
            else:
                self.type_digit(number, new, token, color)
            self.remove(number, *number)
            self.add(new)
            self.play(
                token.animate.set_color(MUTED).scale(1 / 1.1),
                run_time=self.SETTLE_TIME,
            )
            self.wait(self.SETTLE_HOLD)
            number, value = new, new_value
        assert value == target
        self.play(
            number.animate.set_color(MUTED),
            colon.animate.set_color(MUTED),
            run_time=0.3,
        )
        self.wait(0.2)
        return number

    def append_digit(self, value, buttons, number, colon, tokens, y, digit):
        color = self.color(digit)
        line = self.text("0: " + " ".join(f"[{b}]" for b in [*buttons, digit]), y)
        token = line[-len(digit) - 2 :]
        new = self.number(self.press(value, digit), y)

        self.play(
            *(m.animate.set_color(WHITE) for m in (number, colon, *tokens)),
            run_time=self.HIGHLIGHT_TIME,
        )
        self.wait(self.HIGHLIGHT_HOLD)
        self.play(
            *(m.animate.set_color(MUTED) for m in tokens),
            FadeIn(token),
            run_time=self.CHANGE_TIME,
        )
        self.wait(self.SETTLE_HOLD)
        self.highlight(token, color)
        self.play(
            *(old.animate.move_to(target) for old, target in zip(number, new)),
            TransformFromCopy(token[1], new[-1], path_arc=-0.4 * PI),
            run_time=0.8,
        )
        self.remove(number, *number)
        self.add(new)
        self.play(
            token.animate.set_color(MUTED).scale(1 / 1.1), run_time=self.SETTLE_TIME
        )
        self.wait(1)
        self.play(*(m.animate.set_color(MUTED) for m in (new, colon)), run_time=0.3)

    def construct(self):
        self.camera.background_color = BACKGROUND

        rows = []
        for n, (target, buttons) in enumerate(self.METHODS):
            y = ((len(self.METHODS) - 1) / 2 - n) * self.ROW_GAP - 0.2
            line = self.text("0: " + " ".join(f"[{b}]" for b in buttons), y)
            tokens = []
            start = 2
            for button in buttons:
                end = start + len(button) + 2
                tokens.append(line[start:end])
                start = end
            rows.append((target, buttons, line[:1], line[1], tokens, y))

        self.play(
            FadeIn(*(m for _, _, number, colon, tokens, _ in rows for m in (number, colon, *tokens))),
            run_time=0.5,
        )
        self.wait(0.5)
        numbers = [self.run_method(*row) for row in rows]
        self.wait(0.5)
        target, buttons, _, colon, tokens, y = rows[1]
        self.append_digit(target, buttons, numbers[1], colon, tokens, y, "9")
        self.wait(0.8)
