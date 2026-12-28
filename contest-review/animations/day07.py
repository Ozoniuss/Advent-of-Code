from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_7(Scene):
    INPUT = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
    POINTS = {
        "A": (10606, 13707),
        "B": (10623, 13546),
        "C": (10410, 13777),
        "D": (10501, 13717),
        "E": (10379, 13888),
        "F": (9960, 13817),
        "SHOVEL": (10185, 13797),
    }
    FREE = {"H": (0.7, -1.9), "G": (1.0, -1.9)}
    NUDGE = {"C": (-0.5, -0.32), "SHOVEL": (-0.25, -0.16)}
    COORDS_SIDE = {"A": (-0.2, 0.42), "E": (-1.02, 0.42), "F": (-1.02, 0.42)}
    DISTANCE_SIDE = {"B": (0.85, 0), "C": (-0.35, -0.42), "G": (0, -0.45)}

    AT = HIGHLIGHTS[0]
    BETWEEN = HIGHLIGHTS[1]
    FROM = HIGHLIGHTS[2]

    INPUT_X = -6.6
    ROW_GAP = 0.52
    HIGHLIGHT_TIME = 0.3
    DRAW_TIME = 0.7
    HOLD = 1.2
    SETTLE_TIME = 0.3

    def text(self, content, size, color=WHITE):
        return Text(content, font=FONT, weight=WEIGHT, font_size=size, color=color)

    def place(self, name):
        if name in self.FREE:
            x, y = self.FREE[name]
        else:
            px, py = self.POINTS[name]
            dx, dy = self.NUDGE.get(name, (0, 0))
            x, y = -0.3 + (px - 9960) * 0.00814 + dx, (py - 13717) * 0.0145 + dy
        return RIGHT * x + UP * y

    def letter(self, name):
        if name in self.letters:
            return []
        self.letters[name] = self.text(name, 30).move_to(self.place(name))
        return [FadeIn(self.letters[name])]

    def coordinates(self, name, value):
        x, y = self.COORDS_SIDE[name]
        label = self.text(f"({value})", 20, self.AT)
        label.move_to(self.place(name) + RIGHT * x + UP * y, aligned_edge=LEFT)
        return [*self.letter(name), FadeIn(label)]

    def distance(self, name, value, origin):
        x, y = self.DISTANCE_SIDE[name]
        start, end = self.place(origin), self.place(name)
        label = self.text(value, 20, self.FROM).move_to((start + end) / 2 + RIGHT * x + UP * y)
        shown = [*self.letter(origin), *self.letter(name), FadeIn(label)]
        if name not in self.FREE:
            arrow = Arrow(
                start, end, buff=0.27, color=self.FROM, stroke_width=4, tip_length=0.16,
                max_stroke_width_to_length_ratio=20,
            )
            shown.append(GrowArrow(arrow))
        return shown

    def between(self, name, first, second):
        shown = [*self.letter(first), *self.letter(second), *self.letter(name)]
        middle = self.letters[name]
        for end in (first, second):
            start, stop = self.place(end), self.place(name)
            direction = normalize(stop - start)
            gap = 0.27 if name != "SHOVEL" else middle.width / 2 + 0.12
            line = Line(start + direction * 0.27, stop - direction * gap, color=self.BETWEEN)
            across = rotate_vector(direction, PI / 2) * 0.1
            tick = Line(line.get_center() - across, line.get_center() + across, color=self.BETWEEN)
            shown.append(Create(VGroup(line, tick)))
        return shown

    def construct(self):
        self.camera.background_color = BACKGROUND
        self.letters = {}

        lines = self.INPUT.splitlines()
        rows = []
        for n, line in enumerate(lines):
            y = ((len(lines) - 1) / 2 - n) * self.ROW_GAP
            row = self.text("E" + line, 20)
            row.shift(UP * (y - row[0].get_bottom()[1]))
            rows.append(row[1:].set_x(self.INPUT_X, direction=LEFT))

        self.play(FadeIn(*rows), run_time=0.5)
        self.wait(0.5)

        kinds = [
            (self.AT, " at ", lambda w: self.coordinates(w[0], w[3])),
            (self.FROM, " from ", lambda w: self.distance(w[0], w[2], w[4])),
            (self.BETWEEN, " between ", lambda w: self.between(w[0], w[3], w[5])),
        ]
        for color, word, draw in kinds:
            matches = [(line, row) for line, row in zip(lines, rows) if word in line]
            self.play(
                *(row.animate.set_color(color) for _, row in matches),
                run_time=self.HIGHLIGHT_TIME,
            )
            self.play(
                *(shown for line, _ in matches for shown in draw(line.split())),
                run_time=self.DRAW_TIME,
            )
            self.wait(self.HOLD)
            self.play(
                *(row.animate.set_color(MUTED) for _, row in matches),
                run_time=self.SETTLE_TIME,
            )

        self.wait(0.4)
        unknown = self.text("(?, ?)", 26, self.AT).next_to(self.letters["SHOVEL"], DOWN, buff=0.2)
        self.play(FadeIn(unknown), run_time=0.4)
        self.wait(1.5)
