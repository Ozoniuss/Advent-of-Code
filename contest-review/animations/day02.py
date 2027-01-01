# Both parts in one video.

from types import SimpleNamespace

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RAINBOW, RED_ARROW, WEIGHT


class day_2(Scene):
    PROGRAM = "obbvb"
    COLORS = "roygbv"
    LOOKAHEAD = 5
    MARGIN = 1.2
    STRING_Y = -0.4
    INTRO_PITCH = 1.5
    # x, y, degrees, width, height: y and r are eyebrows, o and g eyes, b the nose, v the frown
    SAD_FACE = {
        "r": (1.25, 1.44, 60, 1.55, 1.55),
        "o": (-1.09, 0.4, 0, 1.21, 1.21),
        "y": (-1.25, 1.44, -40, 1.15, 1.15),
        "g": (1.09, 0.19, 0, 1.44, 1.44),
        "b": (0, -0.29, 0, 1.15, 1.15),
        "v": (0, -1.61, 180, 2.54, 1.05),
    }

    def rearranged(self):
        remaining = list(self.PROGRAM)
        position = 0
        result = ""
        while remaining:
            best = max(remaining, key=lambda c: (self.COLORS.index(c) - position - 1) % 6)
            remaining.remove(best)
            position = self.COLORS.index(best)
            result += best
        return result

    def fade(self, height):
        style = dict(height=height, stroke_width=0)
        cover = dict(color=[BACKGROUND, BACKGROUND])

        left = Rectangle(width=self.MARGIN - 0.1, **style).set_fill(**cover, opacity=[1, 0])
        left.set_sheen_direction(RIGHT).to_edge(LEFT, buff=0)
        end = Rectangle(width=0.7, **style).set_fill(BACKGROUND, opacity=1)
        end.to_edge(RIGHT, buff=0)
        right = Rectangle(width=3.5, **style).set_fill(**cover, opacity=[0, 1])
        right.set_sheen_direction(RIGHT).next_to(end, LEFT, buff=0)
        return VGroup(left, right, end).set_y(self.STRING_Y).set_z_index(1)

    def runner(self, program, color, side):
        style = dict(font=FONT, weight=WEIGHT, font_size=36, color=WHITE)
        travelled = ValueTracker(0)

        header = Text(f"program:  {program}", **style)
        header.to_edge(UP, buff=0.7).to_edge(side, buff=self.MARGIN)
        header[:8].set_color(MUTED)

        def distance_line():
            line = Text(f"distance: {round(travelled.get_value())}", **style)
            line[:9].set_color(MUTED)
            return line.align_to(header, LEFT).align_to(header[0], UP).shift(DOWN * 0.65)

        above = side is RIGHT
        arrow = Arrow(UP * 0.6, DOWN * 0.6, buff=0, color=color, stroke_width=8)
        if not above:
            arrow.rotate(PI)
        arrow.next_to(self.sequence, UP if above else DOWN, buff=0.3)
        arrow.set_x(self.start).set_z_index(2)

        return SimpleNamespace(
            program=program,
            color=color,
            header=header,
            letters=header[8:],
            distance=always_redraw(distance_line),
            travelled=travelled,
            arrow=arrow,
            position=None,
        )

    def unlight(self, mobject):
        return mobject.animate.set_color(WHITE).scale(1 / 1.2)

    def light(self, mobject, color):
        return mobject.animate.set_color(color).scale(1.2)

    def place(self, letters, run_time):
        self.play(
            LaggedStart(*(FadeIn(m, scale=0.5) for m in letters), lag_ratio=0.25),
            run_time=run_time,
        )

    def move_letters(self, letters, shapes, start, end, colors, run_time):
        # Turns the letters for real; Transform would squash the v flat halfway through.
        def update(group, alpha):
            for i, letter in enumerate(group):
                x, y, angle, width, height = interpolate(np.array(start[i]), np.array(end[i]), alpha)
                letter.become(shapes[i])
                letter.stretch(width, 0).stretch(height, 1).move_to([x, y, 0])
                letter.rotate(angle * DEGREES)
                letter.set_color(interpolate_color(*(ManimColor(c[i]) for c in colors), alpha))

        self.play(UpdateFromAlphaFunc(letters, update, rate_func=smooth), run_time=run_time)

    def show_colors(self, letters):
        in_sequence = letters.copy()
        for i, letter in enumerate(letters):
            letter.set_x((i - (len(letters) - 1) / 2) * self.INTRO_PITCH)
        letters.set_y(0)

        self.place(letters, run_time=1)
        self.wait(0.3)
        self.play(*(self.light(m, c) for m, c in zip(letters, RAINBOW)), run_time=0.3)
        self.wait(0.8)

        def pose(letter, scale):
            return (*letter.get_center()[:2], 0, scale, scale)

        row = [pose(m, 1.2) for m in letters]
        face = [self.SAD_FACE[c] for c in self.COLORS]
        home = [pose(m, 1) for m in in_sequence]
        white = [WHITE] * len(letters)
        self.move_letters(letters, in_sequence, row, face, (RAINBOW, RAINBOW), run_time=0.8)
        self.wait(1)
        self.move_letters(letters, in_sequence, face, home, (RAINBOW, white), run_time=0.8)

    def fill_line(self, size):
        edge = config.frame_width / 2
        visible = [m for m in self.sequence if m.get_left()[0] < edge]
        for start in range(size, len(visible), size):
            self.play(FadeIn(VGroup(*visible[start:start + size])), run_time=0.2)
            self.wait(0.1)
        self.add(self.sequence)

    def stops(self, program):
        position = 0
        result = []
        for char in program:
            position = self.letters.index(char, position + 1)
            result.append(position)
        return result

    def overflow(self, first, last):
        # How far the sequence has to move left to keep these positions in view.
        overflow = self.sequence[last + self.LOOKAHEAD].get_right()[0] - self.limit
        room = self.sequence[first].get_left()[0] + config.frame_width / 2 - self.MARGIN
        return max(0, min(overflow, room))

    def advance(self, run, move_time):
        sequence = self.sequence
        for i, position in enumerate(self.stops(run.program)):
            changes = [self.light(run.letters[i], run.color), self.light(sequence[position], run.color)]
            if i:
                changes += [self.unlight(run.letters[i - 1]), self.unlight(sequence[run.position])]
            run.position = position
            self.play(*changes, run_time=0.3)
            self.wait(0.2)

            overflow = self.overflow(position, position)
            moves = [
                run.arrow.animate.set_x(sequence[position].get_center()[0] - overflow),
                run.travelled.animate.set_value(position),
            ]
            if overflow:
                moves.append(sequence.animate.shift(LEFT * overflow))
            self.play(*moves, run_time=move_time)
            self.wait(0.2)

    def sweep(self, runners, run_time):
        # All arrows move without stopping and arrive together, so the longer program goes faster.
        stops = [self.stops(run.program) for run in runners]
        ends = [s[-1] for s in stops]
        overflow = self.overflow(min(ends), max(ends))
        centers = [self.sequence[end].get_center()[0] for end in ends]
        sequence = self.sequence.copy()
        letters = [run.letters.copy() for run in runners]

        def lit(value):
            return smooth(np.clip(value, 0, 1))

        def paint(mobject, original, color, amount):
            mobject.become(original)
            mobject.set_color(interpolate_color(WHITE, ManimColor(color), amount))
            mobject.scale(1 + 0.2 * amount)

        def update(_, alpha):
            shift = LEFT * overflow * alpha
            self.sequence.become(sequence)
            for run, positions, end, center, original in zip(runners, stops, ends, centers, letters):
                at = interpolate(-1, end, alpha)  # the arrows start one letter before the first
                run.travelled.set_value(max(0, at))
                run.arrow.set_x(interpolate(self.start, center, alpha) + shift[0])
                for i, position in enumerate(positions):
                    amount = lit(at - (positions[i - 1] if i else -1))
                    if position != end:
                        amount -= lit(at - position)
                    paint(run.letters[i], original[i], run.color, amount)
                paint(self.sequence[end], sequence[end], run.color, lit(at - end + 1))
            self.sequence.shift(shift)

        parts = [self.sequence, *(m for run in runners for m in (run.arrow, run.header))]
        group = Group(*parts)
        self.play(UpdateFromAlphaFunc(group, update, rate_func=smooth), run_time=run_time)
        self.remove(group)
        self.add(*parts)

    def rearrange(self, first, second):
        moving = first.letters.copy()
        first.letters.set_opacity(0)
        self.add(moving)
        self.play(moving.animate.scale(1.4), run_time=0.3)
        self.wait(0.2)

        final = second.letters.copy().scale(1.4).move_to(moving)
        places = []
        for char in first.program:
            places.append(next(
                n for n, c in enumerate(second.program) if c == char and n not in places
            ))
        self.play(
            *(m.animate(path_arc=PI / 2).move_to(final[n]) for m, n in zip(moving, places)),
            run_time=0.5,
        )
        self.wait(0.3)

        first.letters.set_opacity(1)
        self.play(
            *(Transform(m, second.letters[n].copy()) for m, n in zip(moving, places)),
            Write(first.letters),
            run_time=0.8,
        )
        self.remove(moving, *moving)
        self.add(second.letters)
        self.play(FadeIn(second.header[:8], second.distance), run_time=0.2)

    def construct(self):
        self.camera.background_color = BACKGROUND

        self.letters = self.COLORS * (len(self.PROGRAM) + 6)
        sequence = Text(self.letters, font=FONT, weight=WEIGHT, font_size=72, color=WHITE)
        sequence.to_edge(LEFT, buff=self.MARGIN).set_y(self.STRING_Y)
        self.sequence = sequence

        home = sequence.get_x()
        pitch = (sequence[6].get_left()[0] - sequence[0].get_left()[0]) / 6
        edge = config.frame_width / 2
        self.limit = edge - 0.7 - pitch
        self.start = sequence[0].get_center()[0] - pitch

        size = len(self.COLORS)
        self.show_colors(sequence[:size])
        self.add(self.fade(height=1.5))
        self.wait(0.2)
        self.fill_line(size)
        self.wait(0.5)

        first = self.runner(self.PROGRAM, HIGHLIGHTS[0], LEFT)
        second = self.runner(self.rearranged(), RED_ARROW, RIGHT)

        self.play(FadeIn(first.header), run_time=0.4)
        self.wait(0.3)
        self.play(first.letters.animate.scale(1.4), run_time=0.3)
        self.wait(0.4)
        self.play(first.letters.animate.scale(1 / 1.4), run_time=0.3)
        self.wait(0.2)
        self.play(FadeIn(first.distance), GrowArrow(first.arrow), run_time=0.6)
        self.wait(0.6)
        self.advance(first, move_time=0.7)
        self.wait(0.6)

        self.play(
            self.unlight(first.letters[-1]),
            self.unlight(sequence[first.position]),
            run_time=0.2,
        )
        self.play(
            sequence.animate.set_x(home),
            first.arrow.animate.set_x(self.start),
            first.travelled.animate.set_value(0),
            run_time=0.6,
        )
        self.wait(0.3)
        self.rearrange(first, second)
        self.wait(0.4)
        self.play(GrowArrow(second.arrow), run_time=0.4)
        self.wait(0.4)
        self.sweep([first, second], run_time=2)
        self.wait(0.3)

        second.distance.clear_updaters()
        better = VGroup(second.header, second.distance)
        self.play(better.animate.scale(1.2, about_edge=DOWN), run_time=0.4)
        self.wait(0.8)
