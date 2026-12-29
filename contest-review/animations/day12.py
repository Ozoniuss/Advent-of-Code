from collections import deque

from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT

ROOMS = {
    "T": ("##.## ##..# ..#.. #...# ##.##", "92tt9 2929t TTt2T ttt29 99t9t"),
    "t": ("##.## ##..# ..#.. #..## ##.##", "t9tt9 9t2tt t9t9t tt22t 9tt29"),
    "9": ("##.## ###.# ..#.. #.### ##.##", "92229 ttt9t t2ttt t9t29 9tt9t"),
    "2": ("##.## #..## ..#.. ##..# ##.##", "92299 222t2 222t2 9t222 29229"),
}
WALLS, LETTERS = 0, 1
SIZE = 5
LETTER_FONT = 160
GRID_FONT = 60
GRID_CELL = 0.8


def text(content, size):
    return Text(content, font=FONT, weight=WEIGHT, font_size=size, color=MUTED)


def cell_position(r, c, cell):
    middle = (SIZE - 1) / 2
    return RIGHT * (c - middle) * cell + UP * (middle - r) * cell


def grid(pattern, center=ORIGIN, font_size=GRID_FONT, cell=GRID_CELL):
    glyphs = {char: text(char, font_size) for char in set(pattern) - {" "}}
    height = text("T", font_size).height
    cells = VGroup()
    for r, row in enumerate(pattern.split()):
        for c, char in enumerate(row):
            position = center + cell_position(r, c, cell)
            glyph = glyphs[char].copy().set_x(position[0])
            cells.add(glyph.set_y(position[1] - height / 2, direction=DOWN))
    return cells


class day_12(Scene):
    LETTER_X = -5.2
    WALLS_X = -1.2
    LETTERS_X = 4.2
    HIGHLIGHT_TIME = 0.3
    HIGHLIGHT_HOLD = 0.7
    SHOW_HOLD = 0.4

    START = "T"
    CELL = 0.3
    WALL_FONT = 24
    PATH_TIME = 0.7
    LONG_PATH_TIME = 1.5

    def highlight(self, parts):
        lit = None
        for part in parts:
            settle = [lit.animate.set_color(MUTED)] if lit else []
            self.play(part.animate.set_color(WHITE), *settle, run_time=self.HIGHLIGHT_TIME)
            self.wait(self.HIGHLIGHT_HOLD)
            lit = part
        self.play(lit.animate.set_color(MUTED), run_time=self.HIGHLIGHT_TIME)

    def show_rooms(self):
        previous = None
        for name, (walls, letters) in ROOMS.items():
            parts = [
                text(name, LETTER_FONT).move_to(RIGHT * self.LETTER_X),
                grid(walls, RIGHT * self.WALLS_X),
                grid(letters, RIGHT * self.LETTERS_X),
            ]
            if previous:
                self.play(FadeOut(*previous), FadeIn(*parts), run_time=0.2)
                self.wait(self.SHOW_HOLD)
            else:
                self.play(FadeIn(*parts), run_time=0.5)
                self.wait(0.5)
                self.highlight(parts)
            previous = parts

        self.wait(0.6)
        return previous

    def expand(self, rows, mode):
        return [
            "".join(ROOMS[name][mode].split()[r] for name in row)
            for row in rows
            for r in range(SIZE)
        ]

    def shortest_path(self, rows):
        queue = deque((r, 0) for r, row in enumerate(rows) if row[0] == ".")
        previous = {start: None for start in queue}
        while queue:
            r, c = position = queue.popleft()
            if c == len(rows[0]) - 1:
                path = []
                while position:
                    path.append(position)
                    position = previous[position]
                return path[::-1]
            for dr, dc in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                near = r + dr, c + dc
                if near in previous or not 0 <= near[0] < len(rows) or near[1] < 0:
                    continue
                if rows[near[0]][near[1]] == ".":
                    previous[near] = position
                    queue.append(near)

    def path_line(self, rows, cell, width):
        path = self.shortest_path(rows)
        middle = (len(rows) - 1) / 2
        line = VMobject(stroke_color=HIGHLIGHTS[0], stroke_width=width)
        line.set_points_as_corners(
            [RIGHT * (c - middle) * cell + UP * (middle - r) * cell for r, c in path]
        )
        return line, len(path) - 1

    def expand_letter(self, previous, mode):
        names = ROOMS[self.START][LETTERS]
        room = SIZE * self.CELL
        centers = [cell_position(r, c, room) for r in range(SIZE) for c in range(SIZE)]

        start = text(self.START, LETTER_FONT).move_to(ORIGIN)
        self.play(FadeOut(*previous), FadeIn(start), run_time=0.5)
        self.wait(0.5)

        letters = grid(names)
        self.play(FadeOut(start), FadeIn(letters, scale=0.4), run_time=0.6)
        self.wait(0.6)

        for letter, target in zip(letters, grid(names, cell=room)):
            letter.target = target
        self.play(*(MoveToTarget(letter) for letter in letters), run_time=0.8)
        self.wait(0.4)

        blocks = [
            grid(ROOMS[name][mode], center, self.WALL_FONT, self.CELL)
            for name, center in zip(names.replace(" ", ""), centers)
        ]
        self.play(letters[0].animate.set_color(WHITE), run_time=0.3)
        self.wait(0.4)
        blocks[0].set_color(WHITE)
        self.play(FadeOut(letters[0]), FadeIn(blocks[0], scale=0.4), run_time=0.6)
        self.wait(0.7)

        self.play(
            blocks[0].animate.set_color(MUTED),
            FadeOut(*letters[1:]),
            *(FadeIn(block, scale=0.4) for block in blocks[1:]),
            run_time=0.7,
        )
        self.wait(0.5)
        return blocks, self.expand(names.split(), mode)

    def picture(self, blocks):
        camera = Camera(background_opacity=0)
        camera.capture_mobjects(blocks)
        pixels = camera.pixel_array.copy()
        pixels[..., :3] = color_to_int_rgb(ManimColor(MUTED))
        image = ImageMobject(pixels)
        return image.set(height=config.frame_height)

    def expand_mundane(self, previous):
        walls, rows = self.expand_letter(previous, WALLS)
        line, steps = self.path_line(rows, self.CELL, 10)
        assert steps == 40
        self.play(Create(line), run_time=self.PATH_TIME, rate_func=linear)
        self.wait(1)
        return [*walls, line]

    def expand_recursive(self, previous):
        blocks, names = self.expand_letter(previous, LETTERS)
        self.wait(0.5)

        cell = self.CELL / SIZE
        middle = (len(names) - 1) / 2
        walls = [
            grid(
                ROOMS[name][WALLS],
                RIGHT * (c - middle) * self.CELL + UP * (middle - r) * self.CELL,
                self.WALL_FONT / SIZE,
                cell,
            )
            for r, row in enumerate(names)
            for c, name in enumerate(row)
        ]
        picture = self.picture(walls)

        first = blocks[0][0]
        self.play(first.animate.set_color(WHITE), run_time=0.3)
        self.wait(0.4)
        walls[0].set_color(WHITE)
        self.play(FadeOut(first), FadeIn(walls[0], scale=0.4), run_time=0.6)
        self.wait(0.7)

        self.play(
            FadeOut(walls[0], *blocks[0][1:], *blocks[1:]),
            FadeIn(picture),
            run_time=0.7,
        )
        self.wait(0.5)

        line, _ = self.path_line(self.expand(names, WALLS), cell, 4)
        self.play(Create(line), run_time=self.LONG_PATH_TIME, rate_func=linear)
        self.wait(1.5)

    def construct(self):
        self.camera.background_color = BACKGROUND
        previous = self.show_rooms()
        previous = self.expand_mundane(previous)
        self.expand_recursive(previous)
