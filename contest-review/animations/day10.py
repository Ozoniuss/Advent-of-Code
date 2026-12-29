from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RED_ARROW, WEIGHT


class day_10(Scene):
    REGION = [
        "###################",
        "#@#...#@....#@....#",
        "#.#.#.#.###.#.#####",
        "#...#.#.#.#.#.#...#",
        "#.#####.#.#.#.#.#.#",
        "#....S#...#S#...#S#",
        "###################",
    ]
    ROUTES = ["DDDDRRRR", "RRRRDDDD", "DDDDRRUURRDD"]
    STEPS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    ANGLES = {"U": 0, "L": PI / 2, "D": PI, "R": -PI / 2}
    TOGETHER = "RRRRDLLLLDDDDRRUURRDD"
    SLOW_STEPS = 3
    DEMO = "DU"
    MIDDLE = range(6, 13)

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
    STEP_TIME = 0.08
    TOTAL_Y = -2.75
    RAMP = 0.12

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

    def press(self, direction, blocked=False):
        key, robot = self.keys[direction], self.robots[1]
        cap, arrow = key
        color = RED_ARROW if blocked else HIGHLIGHTS[1]
        self.play(
            cap.animate.scale(0.9).set_stroke(color).set_fill(color),
            arrow.animate.scale(0.9).set_fill(BACKGROUND),
            run_time=0.12,
        )
        dr, dc = self.STEPS[direction]
        step = (RIGHT * dc + DOWN * dr) * self.CELL * self.ZOOM
        if blocked:
            nudge = robot.animate(run_time=0.35, rate_func=there_and_back)
            self.play(nudge.shift(step * 0.15))
        else:
            self.play(robot.animate(run_time=0.35).shift(step))
        self.play(Restore(key), run_time=0.15)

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
            run_time=self.STEP_TIME * len(route),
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
        self.play(
            *(Restore(number) for number in numbers),
            FadeIn(*marks[1:-2:2], *marks[-2:]),
            run_time=0.8,
        )

    def reset(self, strings, icons):
        keys = VGroup(*self.keys.values()).scale(0.8).move_to(RIGHT * self.SMALL_KEYS_X)
        self.play(
            FadeOut(*self.trails, *strings, *icons, self.line),
            *(
                robot.animate.move_to(self.cell(*start))
                for robot, start in zip(self.robots, self.starts)
            ),
            *(dot.animate.set_opacity(1) for dot in self.dots.values()),
            run_time=0.7,
        )
        self.play(FadeIn(keys), run_time=0.4)
        self.wait(0.3)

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
        letters.width = VGroup(self.middle, self.sides).width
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

        for n in range(self.SLOW_STEPS):
            key = self.keys[self.TOGETHER[n]]
            pressed = key.copy().scale(0.9)
            pressed[0].set_stroke(WHITE).set_fill(WHITE)
            pressed[1].set_fill(BACKGROUND)
            self.play(
                Transform(key, pressed, rate_func=there_and_back_with_pause),
                UpdateFromAlphaFunc(
                    moving,
                    lambda _, t, n=n: advance(n + smooth(t), 0.25 * there_and_back(t)),
                    rate_func=linear,
                ),
                run_time=0.5,
            )
            self.wait(0.15)
        board = VGroup(self.middle, self.sides, *self.robots, trails, letters)
        self.play(
            FadeOut(*self.keys.values()),
            board.animate.shift(LEFT * self.BOARD_X),
            run_time=0.6,
        )
        self.BOARD_X = 0
        rest = len(self.TOGETHER) - self.SLOW_STEPS
        self.play(
            UpdateFromAlphaFunc(moving, lambda _, t: advance(self.SLOW_STEPS + t * rest)),
            run_time=self.STEP_TIME * rest,
            rate_func=self.ramp,
        )
        self.wait(0.7)
        length = self.text(f"length: {len(self.TOGETHER)}", 60, WHITE)
        length[: len("length:")].set_color(MUTED)
        length.move_to(RIGHT * self.BOARD_X + UP * self.TOTAL_Y)
        self.play(
            *(
                ReplacementTransform(letter, length[k * len(length) // len(letters)].copy())
                for k, letter in enumerate(letters)
            ),
            run_time=0.7,
        )
        self.clear()
        self.add(self.middle, self.sides, trails, *self.robots, length)

    def build(self):
        self.camera.background_color = BACKGROUND
        self.starts, self.robots, self.trails, self.dots = [], [], [], {}
        self.middle, self.sides = VGroup(), VGroup()
        for r, row in enumerate(self.REGION):
            for c, char in enumerate(row):
                group = self.middle if c in self.MIDDLE else self.sides
                if char == "@":
                    robot = self.robot(HIGHLIGHTS[len(self.robots)]).shift(self.cell(r, c))
                    self.robots.append(robot.set_z_index(3))
                    self.starts.append((r, c))
                    char = "."
                mark = self.glyph(char, WHITE if char == "S" else MUTED).shift(self.cell(r, c))
                group.add(mark)
                if char == ".":
                    self.dots[r, c] = mark

    def construct(self):
        self.build()
        robot = self.robots[1]
        zoomed = VGroup(self.middle, robot)
        zoomed.save_state()
        center = self.cell(3, 9)
        zoomed.scale(self.ZOOM, about_point=center).shift(RIGHT * self.ZOOM_X - center)

        self.keys = {}
        for direction, x, y in (("U", 0, 0.5), ("L", -1, -0.5), ("D", 0, -0.5), ("R", 1, -0.5)):
            key = self.key(direction)
            key.move_to(RIGHT * (self.KEYS_X + x * self.KEY_GAP) + UP * y * self.KEY_GAP)
            key.save_state()
            self.keys[direction] = key

        self.play(FadeIn(zoomed, *self.keys.values()), run_time=0.5)
        self.wait(0.4)
        for direction in self.DEMO:
            self.press(direction)
            self.wait(0.1)
        self.wait(0.3)
        self.press("L", blocked=True)
        self.wait(0.6)

        self.play(FadeOut(*self.keys.values()), run_time=0.3)
        self.play(Restore(zoomed), run_time=0.9)
        icons = [
            self.robot(color).move_to(RIGHT * self.LIST_X + UP * (1 - n) * self.LIST_GAP)
            for n, color in enumerate(HIGHLIGHTS)
        ]
        self.play(FadeIn(self.sides, self.robots[0], self.robots[2], *icons), run_time=0.5)
        self.wait(0.4)
        walks, strings = zip(*(self.walk(n) for n in range(len(self.robots))))
        self.play(*walks)
        self.wait(0.5)
        self.total(strings)
        self.wait(1.5)
        self.reset(strings, icons)
        self.walk_together()
        self.wait(1.5)
