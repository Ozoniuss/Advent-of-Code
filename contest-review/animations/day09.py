from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, RED_ARROW, WEIGHT


class day_9(Scene):
    SIDES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
    STEPS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}

    RING = ["F-7", "|#|", "L-J"]
    # Around the ring, clockwise. Each piece is in the middle of one group of 3.
    AROUND = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0)]
    # The small map: F (then J) sits here, and these pieces connect to F.
    SPOT = (1, 0)
    ABOVE = (0, 0)
    F_CONNECTIONS = [
        ((1, 1), "-"), ((1, 1), "7"), ((1, 1), "J"),
        ((2, 0), "|"), ((2, 0), "L"), ((2, 0), "J"),
    ]

    INPUT = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    PARTIAL = [
        "F-7#F7",
        "L.....",
        "F..JF.",
        "L..7..",
        "F.....",
        "L-J#LJ",
    ]
    COMPLETE = [
        "F-7#F7",
        "L7|FJ|",
        "FJLJFJ",
        "L7F7L7",
        "FJ|L7|",
        "L-J#LJ",
    ]
    ONE_BY_ONE = [(0, 0), (0, 2), (0, 1), (1, 0), (2, 3)]
    # Gaps of the partial map, with every piece that fits there.
    GAPS = [((3, 1), "-7J"), ((4, 4), "|F7")]

    SMALL = dict(size=3, cell=1.3, x=0)
    BIG = dict(size=6, cell=0.95, x=-1.9)
    PIECES_X = 4.0
    PIECES_GAP = 1.4
    FILLED = HIGHLIGHTS[0]
    LINE = HIGHLIGHTS[1]
    LINE_OPACITY = 0.45
    THIN = 12
    THICK = 16

    # Lengths of the transitions, in frames.
    QUICK = 4
    SWAP = 6
    LIGHT = 9
    FADE = 12
    MOVE = 15
    DRAW = 21

    # Markers on the day 9 audio in Resolve, in frames from its first cut (02:04:57:00).
    PIECES_AT = 35
    RING_AT = 88
    TRIPLES_AT = (123, 133, 143, 153, 163, 173, 183, 193)
    TRIPLES_END = 207
    RING_LINE_AT = 246
    SMALL_MAP_AT = 301
    CONNECTIONS_AT = (375, 384, 393, 402, 411, 420)
    CONNECTIONS_END = 428
    J_AT = 444
    J_RED_AT = 485
    J_WHITE_AT = 512
    WALL_AT = 522
    WALL_RED_AT = 534
    WALL_END = 554  # back to the original colors, then on to the input
    ONE_BY_ONE_AT = (615, 637, 659, 681, 703)
    PARTIAL_AT = 728
    PARTIAL_WHITE_AT = 772
    # When each piece shows up in the first gap, then in the second.
    GAP_PIECES_AT = ((812, 830, 848), (866, 884, 902))
    GAPS_END = 923
    COMPLETE_AT = 938
    COMPLETE_WHITE_AT = 1004
    PATH_AT = 1053
    PATH_END = 1134
    THICK_AT = 1185
    END_AT = 1218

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

    def char(self, char, center, color=None):
        if color is None:
            color = MUTED if char in ".#" else WHITE
        text = Text("E" + char, font=FONT, weight=WEIGHT, font_size=56, color=color)
        mark = text[1]
        return mark.shift(RIGHT * (center[0] - mark.get_x()) + UP * (center[1] - text[0].get_y()))

    def cell(self, grid, at):
        middle = (grid["size"] - 1) / 2
        r, c = at
        return RIGHT * (grid["x"] + (c - middle) * grid["cell"]) + UP * (middle - r) * grid["cell"]

    def draw_map(self, grid, rows):
        return {
            (r, c): self.char(char, self.cell(grid, (r, c)))
            for r, row in enumerate(rows)
            for c, char in enumerate(row)
        }

    def border(self, grid):
        side = grid["size"] * grid["cell"] + 0.3
        return Square(side, color=MUTED, stroke_width=4).set_x(grid["x"])

    def swap(self, grid, marks, changes):
        """Replace characters of a map: {cell: (character, color)}."""
        animations = []
        for at, (char, color) in changes.items():
            new = self.char(char, self.cell(grid, at), color)
            animations += [FadeOut(marks[at]), FadeIn(new)]
            marks[at] = new
        return animations

    def tint(self, marks, color):
        return [mark.animate.set_color(color) for mark in marks]

    def loop(self, grid, rows):
        """The line that follows the pieces around, starting at the top left F."""
        cells, side = [(0, 0)], "R"
        while len(cells) == 1 or cells[-1] != cells[0]:
            r, c = cells[-1]
            dr, dc = self.STEPS[side]
            r, c = r + dr, c + dc
            cells.append((r, c))
            side = self.SIDES[rows[r][c]].replace(self.OPPOSITE[side], "")
        line = VMobject()
        line.set_stroke(self.LINE, width=self.THIN, opacity=self.LINE_OPACITY)
        line.set_points_as_corners([self.cell(grid, at) for at in [*cells, cells[1]]])
        line.joint_type = LineJointType.ROUND
        return line.set_z_index(-1)

    def show_pieces(self):
        spread = self.SMALL["cell"]
        row = {
            char: self.char(char, RIGHT * (n - 2.5) * spread) for n, char in enumerate(self.SIDES)
        }
        self.play_at(self.PIECES_AT, self.FADE, FadeIn(*row.values()))

        self.hold_to(self.RING_AT)
        ring = self.draw_map(self.SMALL, self.RING)
        wall = ring.pop((1, 1))
        moves = []
        for (r, c), mark in ring.items():
            place = mark.copy()
            mark.become(row[self.RING[r][c]])
            moves.append(Transform(mark, place))
        self.remove(*row.values())
        self.play_at(self.RING_AT, self.DRAW, *moves, FadeIn(wall))

        lit = []
        around = self.AROUND * 2
        for n, frame in enumerate(self.TRIPLES_AT):
            triple = around[n : n + 3]
            self.play_at(
                frame,
                self.QUICK,
                *(ring[at].animate.set_color(WHITE).scale(1 / 1.2) for at in lit if at not in triple),
                *(ring[at].animate.set_color(self.FILLED).scale(1.2) for at in triple if at not in lit),
            )
            lit = triple
        self.play_at(
            self.TRIPLES_END - self.SWAP,
            self.SWAP,
            *(ring[at].animate.set_color(WHITE).scale(1 / 1.2) for at in lit),
        )

        line = self.loop(self.SMALL, self.RING)
        self.play_at(self.RING_LINE_AT, 2 * self.DRAW, Create(line, rate_func=linear))
        return ring, VGroup(wall, line)

    def show_connections(self, ring, extras):
        # The F of the ring becomes the F of the small map.
        letter = ring.pop((0, 0))
        marks = self.draw_map(self.SMALL, ["...", "F..", "..."])
        place, marks[self.SPOT] = marks[self.SPOT], letter
        dots = [mark for at, mark in marks.items() if at != self.SPOT]
        border = self.border(self.SMALL)
        self.play_at(
            self.SMALL_MAP_AT,
            self.MOVE,
            FadeOut(extras, *ring.values()),
            FadeIn(border, *dots),
            Transform(letter, place),
        )

        last = None
        for frame, (at, char) in zip(self.CONNECTIONS_AT, self.F_CONNECTIONS):
            changes = {at: (char, self.FILLED)}
            if last not in (None, at):
                changes[last] = (".", None)
            self.play_at(frame, self.QUICK, *self.swap(self.SMALL, marks, changes))
            last = at
        self.play_at(
            self.CONNECTIONS_END, self.SWAP, *self.swap(self.SMALL, marks, {last: (".", None)})
        )
        return marks, border

    def show_blocked(self, marks, border):
        edge = Line(
            border.get_corner(DL), border.get_corner(UL), color=WHITE, stroke_width=10
        )
        changes = {self.SPOT: ("J", None)}
        self.play_at(
            self.J_AT, self.LIGHT, *self.swap(self.SMALL, marks, changes), Create(edge)
        )
        letter = marks[self.SPOT]
        self.play_at(self.J_RED_AT, self.LIGHT, *self.tint([letter, edge], RED_ARROW))
        self.play_at(self.J_WHITE_AT, self.LIGHT, FadeOut(edge), *self.tint([letter], WHITE))

        changes = {self.ABOVE: ("#", None)}
        self.play_at(self.WALL_AT, self.LIGHT, *self.swap(self.SMALL, marks, changes))
        wall = marks[self.ABOVE]
        self.play_at(self.WALL_RED_AT, self.LIGHT, *self.tint([letter, wall], RED_ARROW))
        self.play_at(
            self.WALL_END, self.SWAP, *self.tint([letter], WHITE), *self.tint([wall], MUTED)
        )

    def fill(self, frame, frames, marks, pieces, cells):
        """Bring pieces from the list on the right into the map."""
        moves = []
        for r, c in cells:
            char = self.PARTIAL[r][c]
            piece = pieces[char].copy().set_z_index(1)
            target = self.char(char, self.cell(self.BIG, (r, c)), self.FILLED).set_z_index(1)
            moves += [FadeOut(marks[r, c]), Transform(piece, target)]
            marks[r, c] = piece
        self.play_at(frame, frames, *moves)

    def show_partial(self, small, border):
        marks = self.draw_map(self.BIG, self.INPUT)
        pieces = {}
        for n, char in enumerate(self.SIDES):
            row, column = divmod(n, 2)
            x = self.PIECES_X + (column - 0.5) * self.PIECES_GAP
            pieces[char] = self.char(char, RIGHT * x + UP * (1 - row) * self.PIECES_GAP)
        self.play_at(
            self.frame,
            self.DRAW,
            FadeOut(*small.values()),
            Transform(border, self.border(self.BIG)),
            FadeIn(*marks.values(), *pieces.values()),
        )

        for frame, at in zip(self.ONE_BY_ONE_AT, self.ONE_BY_ONE):
            self.fill(frame, self.MOVE, marks, pieces, [at])
        filled = [at for at in marks if self.cell_differs(at, self.INPUT, self.PARTIAL)]
        rest = [at for at in filled if at not in self.ONE_BY_ONE]
        self.fill(self.PARTIAL_AT, self.DRAW, marks, pieces, rest)
        self.play_at(
            self.PARTIAL_WHITE_AT, self.LIGHT, *self.tint([marks[at] for at in filled], WHITE)
        )
        return marks

    def cell_differs(self, at, before, after):
        r, c = at
        return before[r][c] != after[r][c]

    def show_gaps(self, marks):
        last = None
        for (at, chars), frames in zip(self.GAPS, self.GAP_PIECES_AT):
            for frame, char in zip(frames, chars):
                changes = {at: (char, self.FILLED)}
                if last not in (None, at):
                    changes[last] = (".", None)
                self.play_at(frame, self.SWAP, *self.swap(self.BIG, marks, changes))
                last = at
        self.play_at(
            self.GAPS_END, self.LIGHT, *self.swap(self.BIG, marks, {last: (".", None)})
        )

    def show_complete(self, marks):
        gaps = [at for at in marks if self.cell_differs(at, self.PARTIAL, self.COMPLETE)]
        changes = {(r, c): (self.COMPLETE[r][c], self.FILLED) for r, c in gaps}
        self.play_at(self.COMPLETE_AT, self.DRAW, *self.swap(self.BIG, marks, changes))
        self.play_at(
            self.COMPLETE_WHITE_AT, self.LIGHT, *self.tint([marks[at] for at in gaps], WHITE)
        )
        line = self.loop(self.BIG, self.COMPLETE)
        self.play_at(self.PATH_AT, self.PATH_END - self.PATH_AT, Create(line, rate_func=linear))
        self.play_at(self.THICK_AT, self.FADE, line.animate.set_stroke(width=self.THICK))

    def construct(self):
        self.camera.background_color = BACKGROUND
        ring, extras = self.show_pieces()
        small, border = self.show_connections(ring, extras)
        self.show_blocked(small, border)
        marks = self.show_partial(small, border)
        self.show_gaps(marks)
        self.show_complete(marks)
        self.hold_to(self.END_AT)
