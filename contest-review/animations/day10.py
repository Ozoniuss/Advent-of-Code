from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RED_ARROW, WEIGHT


class day_10(Scene):
    REGION = [
        "###################",
        "#@....#@#...#@....#",
        "#.###.#.#.#.#.#####",
        "#.#.#.#...#.#.#...#",
        "#.#.#.#.#####.#.#.#",
        "#...#S#....S#...#S#",
        "###################",
    ]
    ROUTES = ["RRRRDDDD", "DDDDRRRR", "DDDDRRUURRDD"]
    STEPS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    ANGLES = {"U": 0, "L": PI / 2, "D": PI, "R": -PI / 2}
    TOGETHER = "RRRRDLLLLDDDDRRUURRDD"
    FIRST = range(7)

    CELL = 0.48
    FONT_SIZE = 36
    BOARD_X = -2.15
    ZOOM = 2
    ZOOM_X = -1.6
    KEYS_X = 4.4
    KEY_GAP = 1.45
    SMALL_KEYS_X = 4.7
    LIST_X = 2.95
    LIST_GAP = 0.96
    LETTER_GAP = 0.29
    TOTAL_Y = -2.75
    RAMP = 0.12

    # Lengths of the transitions, in frames.
    PRESS = 4
    COLOR = 9
    FADE = 12
    STEP = 10
    CONNECTED_STEP = 15
    COUNT = 18
    MOVE = 24

    # Markers on the day 10 audio in Resolve, in frames from its first cut (02:06:12:15).
    MAP_AT = 24
    YELLOW_AT = 89
    # Every valid move from the start, each followed by the way back.
    MOVES_AT = ((136, "R"), (162, "L"), (188, "D"), (214, "U"))
    BLOCKED_AT = 243
    BLOCKED_END = 267
    ALL_MAPS_AT = 279
    # Robot by robot: when its shortest path starts and ends.
    PATHS_AT = ((362, 392), (397, 427), (433, 459))
    TOTAL_AT = 460
    BACK_AT = 509
    # The first key presses of TOGETHER, one by one, to show that all robots move at once.
    CONNECTED_AT = (556, 575, 594, 613, 632)
    FINAL_PATH_AT = 666
    FINAL_PATH_END = 784
    END_AT = 813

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

    def cell(self, r, c):
        middle_r = (len(self.REGION) - 1) / 2
        middle_c = (len(self.REGION[0]) - 1) / 2
        return RIGHT * (self.BOARD_X + (c - middle_c) * self.CELL) + UP * (middle_r - r) * self.CELL

    def text(self, content, size, color):
        return Text(content, font=FONT, weight=WEIGHT, font_size=size, color=color)

    def glyph(self, char, color):
        pair = self.text("#" + char, self.FONT_SIZE, color)
        middle = pair[0].get_center()
        return pair[1].shift(UP * -middle[1] + LEFT * pair[1].get_x())

    def robot(self, color):
        cover = Circle(radius=self.CELL * 0.46, color=BACKGROUND, fill_opacity=1, stroke_width=0)
        return VGroup(cover, self.glyph("@", color))

    def arrow(self, direction, size, color):
        shape = [(0, 0.5), (0.42, 0.05), (0.13, 0.05), (0.13, -0.5)]
        points = shape + [(-x, y) for x, y in reversed(shape[1:])]
        arrow = Polygon(
            *(RIGHT * x + UP * y for x, y in points), color=color, fill_opacity=1, stroke_width=0
        )
        return arrow.rotate(self.ANGLES[direction], about_point=ORIGIN).scale(size)

    def key(self, direction):
        cap = RoundedRectangle(
            width=1.3, height=1.3, corner_radius=0.2, color=MUTED, stroke_width=4
        ).set_fill(BACKGROUND, opacity=1)
        return VGroup(cap, self.arrow(direction, 0.65, WHITE).move_to(cap))

    def press(self, frame, direction):
        robot = self.robots[0]
        self.play_at(frame, self.PRESS, *self.push(direction, HIGHLIGHTS[0]))
        self.play_at(self.frame, self.STEP, robot.animate.shift(self.zoomed_step(direction)))
        self.play_at(self.frame, self.PRESS, Restore(self.keys[direction]))

    def push(self, direction, color):
        cap, arrow = self.keys[direction]
        return [
            cap.animate.scale(0.9).set_stroke(color).set_fill(color),
            arrow.animate.scale(0.9).set_fill(BACKGROUND),
        ]

    def zoomed_step(self, direction):
        dr, dc = self.STEPS[direction]
        return (RIGHT * dc + DOWN * dr) * self.CELL * self.ZOOM

    def blocked(self, direction):
        robot = self.robots[0]
        r, c = self.starts[0]
        dr, dc = self.STEPS[direction]
        wall = self.marks[r + dr, c + dc]
        assert self.REGION[r + dr][c + dc] == "#"
        self.play_at(
            self.BLOCKED_AT,
            self.PRESS,
            *self.push(direction, RED_ARROW),
            wall.animate.set_color(RED_ARROW),
        )
        self.play_at(
            self.frame,
            self.FADE,
            robot.animate(rate_func=there_and_back).shift(self.zoomed_step(direction) * 0.2),
        )
        self.play_at(
            self.BLOCKED_END - self.PRESS,
            self.PRESS,
            Restore(self.keys[direction]),
            wall.animate.set_color(MUTED),
        )

    def ramp(self, t):
        t = min(t, 1)
        a = self.RAMP
        speed = 1 / (1 - a)
        if t < a:
            return speed * t * t / (2 * a)
        if t > 1 - a:
            return 1 - speed * (1 - t) ** 2 / (2 * a)
        return speed * (t - a / 2)

    def walk(self, n):
        robot, route, color = self.robots[n], self.ROUTES[n], HIGHLIGHTS[n]
        r, c = self.starts[n]
        tiles = [(r, c)]
        for step in route:
            dr, dc = self.STEPS[step]
            r, c = r + dr, c + dc
            assert self.REGION[r][c] != "#"
            tiles.append((r, c))
        assert self.REGION[r][c] == "S"

        points = [self.cell(*tile) for tile in tiles]
        trail = VMobject(color=color, stroke_width=9, stroke_opacity=0.6).set_z_index(1)
        trail.joint_type = LineJointType.ROUND
        trail.set_cap_style(CapStyleType.ROUND)
        y = (1 - n) * self.LIST_GAP
        letters = VGroup(
            *(
                self.glyph(step, color)
                .shift(RIGHT * (self.LIST_X + 0.5 + i * self.LETTER_GAP) + UP * y)
                .set_opacity(0)
                for i, step in enumerate(route)
            )
        )
        dots = [self.dots[tile] for tile in tiles[:-1]]
        self.add(trail, letters)

        def advance(_, alpha):
            done = alpha * len(route)
            i = min(int(done), len(route) - 1)
            position = interpolate(points[i], points[i + 1], done - i)
            robot.move_to(position)
            trail.set_points_as_corners([*points[: i + 1], position])
            for k, letter in enumerate(letters):
                letter.set_opacity(min(1, max(0, (done - k) * 2)))
            for dot in dots[: i + 1]:
                dot.set_opacity(0)

        self.trails.append(trail)
        walking = UpdateFromAlphaFunc(
            VGroup(robot, trail, letters, *dots),
            advance,
            rate_func=self.ramp,
        )
        return walking, letters

    def total(self, strings):
        counts = [len(route) for route in self.ROUTES]
        parts = [str(counts[0])]
        for count in counts[1:]:
            parts += ["+", str(count)]
        parts += ["=", str(sum(counts))]
        line = self.text(" ".join(parts), 60, WHITE)
        line.move_to(RIGHT * self.BOARD_X + UP * self.TOTAL_Y)
        marks, start = [], 0
        for part in parts:
            marks.append(line[start : start + len(part)])
            start += len(part)
        self.line = line
        numbers = marks[0:-2:2]
        for number, color in zip(numbers, HIGHLIGHTS):
            number.set_color(color)
        for number, string in zip(numbers, strings):
            number.set_z_index(4).save_state()
            number.move_to(string).set_opacity(0)
        self.play_at(
            self.TOTAL_AT,
            self.COUNT,
            *(Restore(number) for number in numbers),
        )
        self.play_at(self.frame, self.COLOR, FadeIn(*marks[1:-2:2], *marks[-2:]))

    def reset(self, strings, icons):
        keys = VGroup(*self.keys.values()).scale(0.8).move_to(RIGHT * self.SMALL_KEYS_X)
        self.play_at(
            self.BACK_AT,
            self.MOVE,
            FadeOut(*self.trails, *strings, *icons, self.line),
            *(
                robot.animate.move_to(self.cell(*start))
                for robot, start in zip(self.robots, self.starts)
            ),
            *(dot.animate.set_opacity(1) for dot in self.dots.values()),
            FadeIn(keys),
        )

    def walk_together(self):
        tiles = [[start] for start in self.starts]
        for step in self.TOGETHER:
            dr, dc = self.STEPS[step]
            for path in tiles:
                r, c = path[-1]
                free = self.REGION[r + dr][c + dc] != "#"
                path.append((r + dr, c + dc) if free else (r, c))
        assert all(self.REGION[r][c] == "S" for r, c in (path[-1] for path in tiles))

        trails = VGroup()
        for color in HIGHLIGHTS:
            trail = VMobject(color=color, stroke_width=9, stroke_opacity=0.6).set_z_index(1)
            trail.joint_type = LineJointType.ROUND
            trail.set_cap_style(CapStyleType.ROUND)
            trails.add(trail)
        letters = self.text(self.TOGETHER, 60, WHITE)
        letters.width = VGroup(self.first, self.others).width
        letters.move_to(RIGHT * self.BOARD_X + UP * self.TOTAL_Y).set_opacity(0)
        dots = VGroup(*self.dots.values())
        moving = VGroup(*self.robots, trails, letters, dots)
        self.add(trails, letters)

        def advance(done, nudge=0):
            i = min(int(done), len(self.TOGETHER) - 1)
            dr, dc = self.STEPS[self.TOGETHER[i]]
            for robot, trail, path in zip(self.robots, trails, tiles):
                position = interpolate(self.cell(*path[i]), self.cell(*path[i + 1]), done - i)
                visited = [path[0]]
                for tile in path[1 : i + 1]:
                    if tile != visited[-1]:
                        visited.append(tile)
                if len(visited) > 1 or path[i] != path[i + 1]:
                    trail.set_points_as_corners([*(self.cell(*t) for t in visited), position])
                    for tile in visited:
                        if tile in self.dots:
                            self.dots[tile].set_opacity(0)
                if path[i] == path[i + 1]:
                    position = position + (RIGHT * dc + DOWN * dr) * self.CELL * nudge
                robot.move_to(position)
            for k, letter in enumerate(letters):
                letter.set_opacity(min(1, max(0, (done - k) * 2)))

        for n, frame in enumerate(self.CONNECTED_AT):
            key = self.keys[self.TOGETHER[n]]
            pressed = key.copy().scale(0.9)
            pressed[0].set_stroke(WHITE).set_fill(WHITE)
            pressed[1].set_fill(BACKGROUND)
            self.play_at(
                frame,
                self.CONNECTED_STEP,
                Transform(key, pressed, rate_func=there_and_back_with_pause),
                UpdateFromAlphaFunc(
                    moving,
                    lambda _, t, n=n: advance(n + smooth(t), 0.25 * there_and_back(t)),
                    rate_func=linear,
                ),
            )

        board = VGroup(self.first, self.others, *self.robots, trails, letters)
        self.play_at(
            self.FINAL_PATH_AT,
            self.FADE,
            FadeOut(*self.keys.values()),
            board.animate.shift(LEFT * self.BOARD_X),
        )
        self.BOARD_X = 0
        shown = len(self.CONNECTED_AT)
        rest = len(self.TOGETHER) - shown
        self.play_at(
            self.frame,
            self.FINAL_PATH_END - self.frame,
            UpdateFromAlphaFunc(
                moving, lambda _, t: advance(shown + t * rest), rate_func=self.ramp
            ),
        )

    def build(self):
        self.camera.background_color = BACKGROUND
        self.starts, self.robots, self.trails, self.dots = [], [], [], {}
        self.marks = {}
        self.first, self.others = VGroup(), VGroup()
        for r, row in enumerate(self.REGION):
            for c, char in enumerate(row):
                group = self.first if c in self.FIRST else self.others
                if char == "@":
                    robot = self.robot(HIGHLIGHTS[len(self.robots)]).shift(self.cell(r, c))
                    self.robots.append(robot.set_z_index(3))
                    self.starts.append((r, c))
                    char = "."
                mark = self.glyph(char, WHITE if char == "S" else MUTED).shift(self.cell(r, c))
                group.add(mark)
                self.marks[r, c] = mark
                if char == ".":
                    self.dots[r, c] = mark

    def construct(self):
        self.build()
        robot = self.robots[0]
        zoomed = VGroup(self.first, robot)
        zoomed.save_state()
        center = self.cell(3, 3)
        robot[1].set_color(WHITE)
        zoomed.scale(self.ZOOM, about_point=center).shift(RIGHT * self.ZOOM_X - center)

        self.keys = {}
        for direction, x, y in (("U", 0, 0.5), ("L", -1, -0.5), ("D", 0, -0.5), ("R", 1, -0.5)):
            key = self.key(direction)
            key.move_to(RIGHT * (self.KEYS_X + x * self.KEY_GAP) + UP * y * self.KEY_GAP)
            key.save_state()
            self.keys[direction] = key

        self.play_at(self.MAP_AT, self.FADE, FadeIn(zoomed, *self.keys.values()))
        self.play_at(self.YELLOW_AT, self.COLOR, robot[1].animate.set_color(HIGHLIGHTS[0]))
        for frame, direction in self.MOVES_AT:
            self.press(frame, direction)
        self.blocked("L")

        self.play_at(
            self.ALL_MAPS_AT, self.MOVE, FadeOut(*self.keys.values()), Restore(zoomed)
        )
        icons = [
            self.robot(color).move_to(RIGHT * self.LIST_X + UP * (1 - n) * self.LIST_GAP)
            for n, color in enumerate(HIGHLIGHTS)
        ]
        self.play_at(
            self.frame,
            self.FADE,
            FadeIn(self.others, *self.robots[1:], *icons),
        )

        strings = []
        for n, (start, end) in enumerate(self.PATHS_AT):
            self.hold_to(start)
            walking, letters = self.walk(n)
            self.play_at(start, end - start, walking)
            strings.append(letters)
        self.total(strings)
        self.reset(strings, icons)
        self.walk_together()
        self.hold_to(self.END_AT)
