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
    FREE = {"X": (0, -0.4), "G": (0.85, -1.9)}
    NUDGE = {"C": (-0.5, -0.32), "SHOVEL": (-0.25, -0.16)}
    COORDS_SIDE = {"A": (-0.2, 0.42), "E": (-1.02, 0.42), "F": (-1.02, 0.42)}
    DISTANCE_SIDE = {"B": (0.85, 0), "C": (-0.35, -0.42)}

    AT = HIGHLIGHTS[0]
    BETWEEN = HIGHLIGHTS[1]
    FROM = HIGHLIGHTS[2]

    INPUT_X = -6.6
    ROW_GAP = 0.52

    # Lengths of the transitions, in frames.
    LIST_FADE = 15
    HIGHLIGHT = 9
    DRAW = 21
    GRAY_OUT = 9
    REVEAL = 12

    # Markers on the day 7 audio in Resolve, in frames from its first cut (02:04:03:07).
    LIST_AT = 44
    # Each kind of line: highlight the rows, draw them on the map, gray out the rows.
    EXACT_AT = (119, 153, 175)
    DISTANCE_AT = (192, 231, 260)
    MIDDLE_AT = (292, 336, 412)
    WHITE_AT = 465  # the whole map turns white
    SHOVEL_AT = 520
    X_AT = 608
    END_AT = 659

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

    def equal(self, name, other):
        label = self.text(f"{name} = {other}", 30).move_to(self.place(name))
        label[1].set_color(self.FROM)
        return [FadeIn(label)]

    def distance(self, name, value, origin):
        if name in self.FREE:
            return self.equal(name, origin)
        x, y = self.DISTANCE_SIDE[name]
        start, end = self.place(origin), self.place(name)
        label = self.text(value, 20, self.FROM).move_to((start + end) / 2 + RIGHT * x + UP * y)
        arrow = Arrow(
            start, end, buff=0.27, color=self.FROM, stroke_width=4, tip_length=0.16,
            max_stroke_width_to_length_ratio=20,
        )
        return [*self.letter(origin), *self.letter(name), FadeIn(label), GrowArrow(arrow)]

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

    def unknown(self, name):
        shown = self.letter(name)
        label = self.text("(?, ?)", 26).next_to(self.letters[name], DOWN, buff=0.2)
        return [*shown, FadeIn(label)]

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

        self.play_at(self.LIST_AT, self.LIST_FADE, FadeIn(*rows))

        kinds = [
            (self.AT, self.EXACT_AT, " at ", lambda w: self.coordinates(w[0], w[3])),
            (self.FROM, self.DISTANCE_AT, " from ", lambda w: self.distance(w[0], w[2], w[4])),
            (self.BETWEEN, self.MIDDLE_AT, " between ", lambda w: self.between(w[0], w[3], w[5])),
        ]
        for color, (highlight, show, gray_out), word, draw in kinds:
            matches = [(line, row) for line, row in zip(lines, rows) if word in line]
            self.play_at(
                highlight, self.HIGHLIGHT, *(row.animate.set_color(color) for _, row in matches)
            )
            self.play_at(
                show, self.DRAW, *(shown for line, _ in matches for shown in draw(line.split()))
            )
            self.play_at(
                gray_out, self.GRAY_OUT, *(row.animate.set_color(MUTED) for _, row in matches)
            )

        on_map = [m for m in self.mobjects if not set(rows) & set(m.get_family())]
        self.play_at(self.WHITE_AT, self.REVEAL, *(m.animate.set_color(WHITE) for m in on_map))

        others = [m for m in on_map if m is not self.letters["SHOVEL"]]
        self.play_at(
            self.SHOVEL_AT,
            self.REVEAL,
            *self.unknown("SHOVEL"),
            *(m.animate.set_color(MUTED) for m in others),
        )
        self.play_at(self.X_AT, self.REVEAL, *self.unknown("X"))
        self.hold_to(self.END_AT)
