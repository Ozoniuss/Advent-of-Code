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
    SCROLL_SPEED = 4  # 24 whole pixels per frame at 1440p30, for smoothness
    REPEATS = 7
    REPEAT_TIME = 0.6
    LIGHT_TIME = 0.2
    SCROLL = REPEATS * REPEAT_TIME + LIGHT_TIME
    SPEED_UP = 1
    SLOW_DOWN = 0.5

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

    def scroll_progress(self, t):
        def ramp(u):
            return u**3 - u**4 / 2

        time = t * self.SCROLL
        left = self.SCROLL - time
        total = self.SCROLL - (self.SPEED_UP + self.SLOW_DOWN) / 2
        if time < self.SPEED_UP:
            return self.SPEED_UP * ramp(time / self.SPEED_UP) / total
        if left < self.SLOW_DOWN:
            return 1 - self.SLOW_DOWN * ramp(left / self.SLOW_DOWN) / total
        return (time - self.SPEED_UP / 2) / total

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

    def show_first_repeat(self):
        first = self.sequence[:len(self.COLORS)]
        self.play(*(self.light(m, c) for m, c in zip(first, RAINBOW)), run_time=0.3)
        self.wait(0.5)
        self.play(*(self.unlight(m) for m in first), run_time=0.3)

    def scroll_repeats(self, distance):
        size = len(self.COLORS)
        original = self.sequence.copy()

        def update(sequence, t):
            time = t * self.SCROLL
            sequence.become(original)
            for group in range(self.REPEATS):
                since = time - group * self.REPEAT_TIME
                lit = smooth(np.clip(since / self.LIGHT_TIME, 0, 1))
                lit -= smooth(np.clip((since - self.REPEAT_TIME) / self.LIGHT_TIME, 0, 1))
                if lit <= 0:
                    continue
                for letter, color in zip(sequence[group * size:(group + 1) * size], RAINBOW):
                    letter.set_color(interpolate_color(WHITE, ManimColor(color), lit))
                    letter.scale(1 + 0.2 * lit)
            sequence.shift(LEFT * distance * self.scroll_progress(t))

        self.play(
            UpdateFromAlphaFunc(self.sequence, update),
            run_time=self.SCROLL,
            rate_func=linear,
        )

    def advance(self, runners, move_time):
        sequence = self.sequence
        for i in range(len(self.PROGRAM)):
            previous = {run.position for run in runners} - {None}
            for run in runners:
                run.position = self.letters.index(run.program[i], (run.position or 0) + 1)
            targets = {run.position: run.color for run in runners}

            changes = [self.light(run.letters[i], run.color) for run in runners]
            if i:
                changes += [self.unlight(run.letters[i - 1]) for run in runners]
            changes += [self.unlight(sequence[n]) for n in previous - targets.keys()]
            for n, color in targets.items():
                if n in previous:
                    changes.append(sequence[n].animate.set_color(color))
                else:
                    changes.append(self.light(sequence[n], color))
            self.play(*changes, run_time=0.3)
            self.wait(0.2)

            first = min(run.position for run in runners)
            last = max(run.position for run in runners)

            overflow = sequence[last + self.LOOKAHEAD].get_right()[0] - self.limit
            room = sequence[first].get_left()[0] + config.frame_width / 2 - self.MARGIN
            overflow = max(0, min(overflow, room))

            moves = []
            for run in runners:
                target = sequence[run.position].get_center()[0] - overflow
                moves += [
                    run.arrow.animate.set_x(target),
                    run.travelled.animate.set_value(run.position),
                ]
            if overflow:
                moves.append(sequence.animate.shift(LEFT * overflow))
            self.play(*moves, run_time=move_time)
            self.wait(0.2)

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
        visible = VGroup(*(m for m in sequence if m.get_left()[0] < edge))
        self.limit = edge - 0.7 - pitch
        self.start = sequence[0].get_center()[0] - pitch

        scrolled = self.SCROLL_SPEED * (self.SCROLL - (self.SPEED_UP + self.SLOW_DOWN) / 2)

        self.add(self.fade(height=1.5))
        self.play(Write(visible), run_time=0.6)
        self.add(sequence)
        self.wait(0.4)
        self.show_first_repeat()
        self.wait(0.2)
        self.scroll_repeats(scrolled)
        self.wait(0.1)
        self.play(sequence.animate.shift(RIGHT * scrolled), run_time=0.15)
        self.wait(0.3)

        first = self.runner(self.PROGRAM, HIGHLIGHTS[0], LEFT)
        second = self.runner(self.rearranged(), RED_ARROW, RIGHT)

        self.play(FadeIn(first.header, first.distance), GrowArrow(first.arrow), run_time=0.6)
        self.wait(0.6)
        self.advance([first], move_time=0.7)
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
        first.position = None
        self.wait(0.3)
        self.rearrange(first, second)
        self.wait(0.4)
        self.play(GrowArrow(second.arrow), run_time=0.4)
        self.wait(0.4)
        self.advance([first, second], move_time=0.7)

        second.distance.clear_updaters()
        better = VGroup(second.header, second.distance)
        self.play(better.animate.scale(1.2, about_edge=DOWN), run_time=0.4)
        self.wait(0.8)
