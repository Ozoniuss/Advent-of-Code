import numpy as np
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


def cell_position(r, c, cell, size=SIZE):
    middle = (size - 1) / 2
    return RIGHT * (c - middle) * cell + UP * (middle - r) * cell


def grid(pattern, center=ORIGIN, font_size=GRID_FONT, cell=GRID_CELL):
    # Small text comes out uneven, so it is written large and scaled down.
    scale = font_size / GRID_FONT
    glyphs = {char: text(char, GRID_FONT).scale(scale) for char in set(pattern) - {" "}}
    height = text("T", GRID_FONT).height * scale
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
    LINE_GAP = 2.4
    ZOOM = 1.12
    MAP_ZOOM = 1.05  # the final map almost fills the screen

    START = "T"
    # The map after the recursive expansions, in rooms, and the size of each room.
    ROOM_COUNT = SIZE * SIZE
    ROOM = 0.3
    ROOM_FONT = 24
    RING = 0.075
    # The shortest path from the left edge to the right edge of the final map.
    PATH_START = (62, 0)
    PATH = (
        "RDRRURRRDRRURRRDRDDDRDRRRURUUURURRRDRRURRRDRRURRRDRRURRRDRDDDRDRRRURUUURURRRDRRU"
        "RRRDRDDDRDRRRDRDDDRDRRRDRDDDRDRRRDRDDDRDRRRDRDDDRDRRRURUUURURRRURUUURURRRURUUURU"
        "RRRURUUURURRRURUUURURRRDRRURRRDRRURRRDRDDDRDRRRURUUURURRRDRRUR"
    )

    # The endless map: the center of the top left letter of the lit room, the spacing, and
    # the rows and columns on screen, counted from that letter.
    CORNER = (-6.2, 2)
    MIDDLE_CORNER = (-2, 2)  # for the map of T alone, in the middle of the screen
    SPACING = 1
    VISIBLE_ROWS = range(-2, 7)
    VISIBLE_COLUMNS = range(14)
    FADED = 0.6

    # Lengths of the transitions, in frames.
    LIGHT = 4
    COLOR = 6
    CHANGE = 8
    REMOVE = 9
    FADE = 12
    QUICK_EXPAND = 10
    EXPAND = 15
    MOVE = 18

    # Markers on the day 12 audio in Resolve, in frames from its first cut (02:07:22:04).
    ROOMS_AT = 104
    EXPANSIONS_AT = 191
    # Each part of T gets white and larger, then goes back: when both start.
    LETTER_AT = (226, 246)
    WALLS_AT = (265, 348)
    LETTERS_AT = (403, 513)
    # The other rooms, then T again, done at 646.
    CYCLE_AT = ((539, "t"), (572, "9"), (605, "2"), (638, "T"))
    CENTER_AT = 689
    # T turns white, then expands.
    RECURSIVE_AT = 767
    # The first two letters expand one by one: when each turns white, and when it expands.
    FIRST_LETTERS_AT = ((787, 793), (805, 811))
    SECOND_OFF_AT = 825
    REMAINING_WHITE_AT = 842
    REMAINING_AT = 864
    MUNDANE_AT = 919
    WAVE_AT = 940
    WAVE_END = 1057
    # The final map gets white and larger, then goes back: when both start.
    MAP_AT = (1095, 1127)
    LEFT_AT = 1185
    RIGHT_AT = 1264
    RINGS_OFF_AT = 1321
    PATH_AT = 1330
    PATH_END = 1417
    ERASE_AT = 1496
    ERASE_END = 1528
    BACK_AT = 1566
    # Eight recursive expansions: T, then seven times a letter of the first column, by its
    # row. They give the rooms 2, 9, t, 9, t, 9 and t.
    ENDLESS_ROWS = (1, 0, 2, 1, 1, 1, 2)
    ENDLESS_AT = (1579, 1597, 1614, 1632, 1650, 1668, 1686, 1703)
    ENDLESS_END = 1721
    # The last cut of the audio, from here to 1792, has its own footage.
    END_AT = 1729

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

    def letter(self, name, x):
        base = text(self.START, LETTER_FONT).move_to(ORIGIN).get_bottom()[1]
        return text(name, LETTER_FONT).set_x(x).set_y(base, direction=DOWN)

    def room_parts(self, name):
        walls, letters = ROOMS[name]
        return [
            self.letter(name, self.LETTER_X),
            grid(walls, RIGHT * self.WALLS_X),
            grid(letters, RIGHT * self.LETTERS_X),
        ]

    def show_rooms(self):
        middle = (len(ROOMS) - 1) / 2
        line = {
            name: self.letter(name, (n - middle) * self.LINE_GAP).set_color(WHITE)
            for n, name in enumerate(ROOMS)
        }
        self.play_at(self.ROOMS_AT, self.FADE, FadeIn(*line.values()))

        parts = self.room_parts(self.START)
        start = line.pop(self.START)
        self.play_at(
            self.EXPANSIONS_AT,
            self.MOVE,
            Transform(start, parts[0]),
            FadeOut(*line.values()),
            FadeIn(*parts[1:]),
        )
        parts[0] = start

        for part, (on, off) in zip(parts, (self.LETTER_AT, self.WALLS_AT, self.LETTERS_AT)):
            part.save_state()
            self.play_at(on, self.CHANGE, part.animate.scale(self.ZOOM).set_color(WHITE))
            self.play_at(off, self.CHANGE, Restore(part))

        for frame, name in self.CYCLE_AT:
            following = self.room_parts(name)
            self.play_at(frame, self.CHANGE, FadeOut(*parts), FadeIn(*following))
            parts = following
        return parts

    def expand(self, rows, mode):
        return [
            "".join(ROOMS[name][mode].split()[r] for name in row)
            for row in rows
            for r in range(SIZE)
        ]

    def expand_recursively(self, start, *maps):
        self.play_at(
            self.CENTER_AT,
            self.MOVE,
            start.animate.move_to(ORIGIN),
            FadeOut(*maps),
        )

        names = ROOMS[self.START][LETTERS]
        block = SIZE * self.ROOM
        letters = grid(names, cell=block)
        blocks = [
            grid(
                ROOMS[name][LETTERS],
                cell_position(*divmod(n, SIZE), block),
                self.ROOM_FONT,
                self.ROOM,
            )
            for n, name in enumerate(names.replace(" ", ""))
        ]
        self.play_at(self.RECURSIVE_AT, self.COLOR, start.animate.set_color(WHITE))
        self.play_at(self.frame, self.FADE, FadeOut(start), FadeIn(letters, scale=0.4))

        lit = []
        for letter, room, (on, frame) in zip(letters, blocks, self.FIRST_LETTERS_AT):
            settle = [part.animate.set_color(MUTED) for part in lit]
            self.play_at(on, self.COLOR, letter.animate.set_color(WHITE), *settle)
            room.set_color(WHITE)
            self.play_at(
                frame, self.QUICK_EXPAND, FadeOut(letter), FadeIn(room, scale=0.4)
            )
            lit = [room]
        self.play_at(self.SECOND_OFF_AT, self.COLOR, lit[0].animate.set_color(MUTED))
        done = len(self.FIRST_LETTERS_AT)
        self.play_at(
            self.REMAINING_WHITE_AT,
            self.COLOR,
            *(letter.animate.set_color(WHITE) for letter in letters[done:]),
        )
        self.play_at(
            self.REMAINING_AT,
            self.EXPAND,
            FadeOut(*letters[done:]),
            *(FadeIn(room, scale=0.4) for room in blocks[done:]),
        )
        return VGroup(*blocks), self.expand(names.split(), LETTERS)

    def picture(self, names, mode):
        """How solid each pixel is when every room is drawn as its letter or its walls."""
        room = round(self.ROOM * config.pixel_height / config.frame_height)
        side = self.ROOM_COUNT * room
        top, left = (config.pixel_height - side) // 2, (config.pixel_width - side) // 2
        drawn = VGroup()
        for n, name in enumerate(ROOMS):
            center = cell_position(0, n, self.ROOM, self.ROOM_COUNT)
            pattern = ROOMS[name][WALLS] if mode == WALLS else name
            if mode == WALLS:
                cells = grid(pattern, center, self.ROOM_FONT / SIZE, self.ROOM / SIZE)
            else:
                offset = cell_position(0, 0, self.ROOM)
                cells = grid(pattern, center - offset, self.ROOM_FONT, self.ROOM)
            drawn.add(cells)
        camera = Camera(background_opacity=0)
        camera.capture_mobjects(drawn)
        solid = camera.pixel_array[top : top + room, left:, 3]
        tiles = {name: solid[:, n * room : (n + 1) * room] for n, name in enumerate(ROOMS)}
        pixels = np.zeros((config.pixel_height, config.pixel_width))
        pixels[top : top + side, left : left + side] = np.block(
            [[tiles[name] for name in row] for row in names]
        )
        return pixels, (slice(top, top + side), slice(left, left + side)), room

    def expand_mundanely(self, blocks, names):
        self.play_at(self.MUNDANE_AT, self.FADE, blocks.animate.set_color(WHITE))
        self.hold_to(self.WAVE_AT)

        # The final map has 15625 characters, so it is drawn once and changed as an image.
        letters, area, room = self.picture(names, LETTERS)
        walls, _, _ = self.picture(names, WALLS)
        white, muted = (np.array(color_to_int_rgb(ManimColor(c))) for c in (WHITE, MUTED))
        steps = np.add.outer(np.arange(self.ROOM_COUNT), np.arange(self.ROOM_COUNT))
        steps = steps / steps.max()

        def frame(alpha):
            # A diagonal wave: letters turn into white walls, which then turn gray.
            time = alpha * 1.3 - steps
            change = np.kron(np.clip(time / 0.1, 0, 1), np.ones((room, room)))
            gray = np.kron(np.clip((time - 0.1) / 0.2, 0, 1), np.ones((room, room)))
            pixels = np.zeros((*letters.shape, 4), dtype=np.uint8)
            pixels[area][..., 3] = letters[area] * (1 - change) + walls[area] * change
            pixels[area][..., :3] = white + (muted - white) * gray[..., None]
            return pixels

        image = ImageMobject(frame(0)).set(height=config.frame_height)
        self.remove(blocks)
        self.add(image)

        def advance(mobject, alpha):
            mobject.pixel_array = frame(alpha)

        self.play_at(
            self.WAVE_AT,
            self.WAVE_END - self.WAVE_AT,
            UpdateFromAlphaFunc(image, advance, rate_func=linear),
        )

        def light(mobject, alpha):
            pixels = frame(1)
            pixels[area][..., :3] = muted + (white - muted) * alpha
            mobject.pixel_array = pixels
            mobject.set(height=config.frame_height * (1 + (self.MAP_ZOOM - 1) * alpha))

        on, off = self.MAP_AT
        self.play_at(on, self.CHANGE, UpdateFromAlphaFunc(image, light, rate_func=smooth))
        self.play_at(
            off,
            self.CHANGE,
            UpdateFromAlphaFunc(image, light, rate_func=lambda t: smooth(1 - t)),
        )
        return image

    def rings(self, rows, column):
        cell = self.ROOM / SIZE
        dot = grid(".", ORIGIN, self.ROOM_FONT / SIZE, cell)
        drop = dot.get_y() - cell_position(0, 0, cell)[1]
        rings = VGroup()
        for r, row in enumerate(rows):
            if row[column] == ".":
                ring = Circle(radius=self.RING, color=HIGHLIGHTS[0], stroke_width=3)
                center = cell_position(r, column % len(row), cell, len(rows))
                rings.add(ring.move_to(center + UP * drop))
        return rings

    def show_path(self, rows):
        left, right = self.rings(rows, 0), self.rings(rows, -1)
        self.play_at(self.LEFT_AT, self.FADE, *(FadeIn(ring, scale=2) for ring in left))
        self.play_at(self.RIGHT_AT, self.FADE, *(FadeIn(ring, scale=2) for ring in right))
        self.play_at(self.RINGS_OFF_AT, self.REMOVE, FadeOut(left, right))

        r, c = self.PATH_START
        path = [(r, c)]
        for step in self.PATH:
            dr, dc = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}[step]
            r, c = r + dr, c + dc
            assert rows[r][c] == "."
            path.append((r, c))
        line = VMobject(stroke_color=HIGHLIGHTS[0], stroke_width=5)
        line.set_points_as_corners(
            [cell_position(*tile, self.ROOM / SIZE, len(rows)) for tile in path]
        )
        self.play_at(
            self.PATH_AT,
            self.PATH_END - self.PATH_AT,
            Create(line, rate_func=linear),
        )
        self.play_at(
            self.ERASE_AT,
            self.ERASE_END - self.ERASE_AT,
            Uncreate(line, rate_func=linear),
        )

    def endless_position(self, r, c, corner=CORNER):
        x, y = corner
        return RIGHT * (x + c * self.SPACING) + UP * (y - r * self.SPACING)

    def endless_letters(self, names, corner=CORNER):
        """The room at row 0, column 0 is solid, and the letters around it fade out."""
        shapes = {name: grid(name, -cell_position(0, 0, GRID_CELL))[0] for name in ROOMS}
        letters = {}
        for (r, c), name in names.items():
            right = max(0, c - SIZE + 1) / (len(self.VISIBLE_COLUMNS) - SIZE + 1)
            beyond = max(0, -r, r - SIZE + 1) / (self.VISIBLE_ROWS[-1] - SIZE + 2)
            far = np.hypot(right, beyond)
            opacity = max(0, self.FADED * (1 - far)) if far else 1
            letter = shapes[name].copy().set_opacity(opacity)
            letters[r, c] = letter.shift(self.endless_position(r, c, corner))
        return letters

    def endless_names(self, names, row):
        """The letters on screen once everything expands, around the room of (row, 0)."""
        following = {}
        for r in self.VISIBLE_ROWS:
            for c in self.VISIBLE_COLUMNS:
                name = names.get((row + r // SIZE, c // SIZE))
                if name:
                    following[r, c] = ROOMS[name][LETTERS].split()[r % SIZE][c % SIZE]
        return following

    def expand_endlessly(self, previous):
        first = self.letter(self.START, 0)
        self.play_at(self.BACK_AT, self.FADE, FadeOut(previous), FadeIn(first))

        steps = [*zip(self.ENDLESS_AT, [*self.ENDLESS_AT[1:], self.ENDLESS_END])]
        start, end = steps.pop(0)
        rows = ROOMS[self.START][LETTERS].split()
        names = {(r, c): name for r, row in enumerate(rows) for c, name in enumerate(row)}
        corner = self.MIDDLE_CORNER
        letters = self.endless_letters(names, corner)
        room = VGroup(*letters.values()).set_color(WHITE)
        self.play_at(start, self.LIGHT, first.animate.set_color(WHITE))
        self.play_at(self.frame, end - self.frame, FadeOut(first), FadeIn(room, scale=0.4))

        middle = SIZE // 2
        for (start, end), row in zip(steps, self.ENDLESS_ROWS):
            others = [
                letter.animate.set_color(MUTED)
                for (r, c), letter in letters.items()
                if (r, c) != (row, 0) and r in range(SIZE) and c < SIZE
            ]
            self.play_at(start, self.LIGHT, *others)

            # Every letter grows into its room, which pushes the others away.
            names = self.endless_names(names, row)
            following = self.endless_letters(names)
            grow = []
            for (r, c), letter in following.items():
                if r in range(SIZE) and c < SIZE:
                    letter.set_color(WHITE)
                parent = self.endless_position(row + r // SIZE, c // SIZE, corner)
                offset = RIGHT * (c % SIZE - middle) + DOWN * (r % SIZE - middle)
                small = letter.copy().scale(1 / SIZE).set_opacity(0)
                small.shift(
                    parent + offset * self.SPACING / SIZE - self.endless_position(r, c)
                )
                grow.append(Transform(small, letter))
                following[r, c] = small
            leave = []
            for (r, c), letter in letters.items():
                room = self.endless_position((r - row) * SIZE + middle, c * SIZE + middle)
                shift = room - self.endless_position(r, c, corner)
                leave.append(letter.animate.shift(shift).set_opacity(0))
            self.play_at(self.frame, end - self.frame, *leave, *grow)
            self.remove(*letters.values())
            letters, corner = following, self.CORNER

    def construct(self):
        self.camera.background_color = BACKGROUND
        blocks, names = self.expand_recursively(*self.show_rooms())
        final_map = self.expand_mundanely(blocks, names)
        self.show_path(self.expand(names, WALLS))
        self.expand_endlessly(final_map)
        self.hold_to(self.END_AT)
