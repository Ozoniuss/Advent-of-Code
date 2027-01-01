from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RED_ARROW, WEIGHT


class day_5(Scene):
    BUTTONS = ["9", "*9", "/2", "1->9", "oct", "bksp"]
    PRESSES = ["9", "*9", "1->9", "/2", "oct", "bksp"]
    # Three buttons each, all with a different result.
    EXAMPLES = [
        ["9", "oct", "bksp"],
        ["9", "/2", "9"],
        ["9", "*9", "1->9"],
        ["9", "9", "oct"],
        ["9", "/2", "*9"],
        ["9", "*9", "oct"],
        ["9", "oct", "9"],
    ]
    # The last button takes the number over the limit.
    TOO_BIG = ["9", "oct", "9", "*9", "9"]
    LIMIT = 10000
    LIST_SIZE = 50
    NUMBER_X = 3.0
    BASELINE = -0.37
    COLUMNS = [-5.1, -2.4]
    ROW_GAP = 1.4
    HIGHLIGHT_TIME = 0.2
    HIGHLIGHT_HOLD = 0.4
    CHANGE_TIME = 0.3
    SETTLE_HOLD = 0.25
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

    def list_line(self, buttons):
        value = 0
        for button in buttons:
            value = self.result(value, button)
        content = " ".join(f"[{b}]" for b in buttons) + f" = {value}"
        line = Text(content, font=FONT, weight=WEIGHT, font_size=self.LIST_SIZE, color=WHITE)
        line.shift(LEFT * line.get_x() + DOWN * line[0].get_y())
        end = len(line) - len(str(value))
        line[end - 1].set_color(MUTED)
        return self.split(line, buttons), line[end - 1], line[end:], value

    def sweep_in(self, letters, run_time):
        length = 5  # how many letters are fading in at any time
        total = len(letters) + length

        def update(_, alpha):
            for n, letter in enumerate(letters):
                letter.set_opacity(smooth(np.clip((alpha * total - n) / length, 0, 1)))

        self.play(UpdateFromAlphaFunc(letters, update, rate_func=linear), run_time=run_time)

    def show_examples(self):
        for buttons in self.EXAMPLES:
            tokens, equals, number, _ = self.list_line(buttons)
            letters = VGroup(*(letter for token in tokens for letter in token), equals, *number)
            self.sweep_in(letters, run_time=0.35)
            self.wait(0.35)
            self.play(FadeOut(letters), run_time=0.1)

    def change_list(self, old, buttons, *animations):
        # Moves what stays to its new place, so the list is always centered.
        new = self.list_line(buttons)
        tokens, equals, number, _ = new
        if old:
            old_tokens, old_equals, old_number, _ = old
            shift = equals.get_center() - old_equals.get_center()
            animations = [
                *(token.animate.move_to(target) for token, target in zip(old_tokens, tokens)),
                old_equals.animate.move_to(equals),
                FadeOut(old_number, shift=shift),
                *animations,
            ]
            appearing = tokens[len(old_tokens) :]
        else:
            appearing = [*tokens, equals]
        self.play(FadeIn(*appearing, number), *animations, run_time=0.25)
        self.clear()
        self.add(*tokens, equals, number)
        return new

    def show_limit(self):
        shown = None
        for count in range(1, len(self.TOO_BIG) + 1):
            shown = self.change_list(shown, self.TOO_BIG[:count])
            self.wait(0.6)
        tokens, _, number, value = shown
        assert value > self.LIMIT

        self.play(
            *(m.animate.set_color(RED_ARROW).scale(1.2) for m in (tokens[-1], number)),
            run_time=0.3,
        )
        self.wait(1.3)
        self.change_list(shown, self.TOO_BIG[:-1], FadeOut(tokens[-1], scale=0.3))
        self.wait(2.5)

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
        self.play(*moves, run_time=0.7)
        self.wait(0.2)
        self.play(FadeIn(number), run_time=0.3)
        self.wait(0.1)
        self.play(number.animate.scale(1.4), run_time=0.3)
        self.wait(0.3)
        self.play(number.animate.scale(1 / 1.4), run_time=0.3)
        self.wait(0.4)

        for button in self.PRESSES:
            number, value = self.press(number, value, button, tokens[button])
        self.wait(1)

        self.play(FadeOut(number, *tokens.values()), run_time=0.3)
        self.wait(0.1)
        self.show_examples()
        self.wait(0.2)
        self.show_limit()
