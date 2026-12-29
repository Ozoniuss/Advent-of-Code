from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_9(Scene):
    BOARD = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    CIRCUIT = [
        "F-7#F7",
        "L7|FJ|",
        "FJLJFJ",
        "L7F7L7",
        "FJ|L7|",
        "L-J#LJ",
    ]
    SIDES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
    DIRECTIONS = {"U": UP, "D": DOWN, "L": LEFT, "R": RIGHT}
    STEPS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}
    DIRECTIONS = {"U": UP, "D": DOWN, "L": LEFT, "R": RIGHT}

    BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    CELL = 0.95
    BOARD_X = -1.9
    PIECES_X = 4.0
    PIECES_GAP = 1.4
    RING = ["F-7", "|#|", "L-J"]
    RING_CELL = 1.3
    ARM_X = 1.0
    ARM_Y = {"D": 0.8, "U": 0.73}
    REPAIRED = HIGHLIGHTS[0]
    MISSING = HIGHLIGHTS[2]
    RESULT_Y = -2.5
    LOOP = HIGHLIGHTS[1]

    def cell(self, r, c):
        middle = (len(self.BOARD) - 1) / 2
        return RIGHT * (self.BOARD_X + (c - middle) * self.CELL) + UP * (middle - r) * self.CELL

    def side(self, board, r, c, side):
        dr, dc = self.STEPS[side]
        r, c = r + dr, c + dc
        if not (0 <= r < len(board) and 0 <= c < len(board[0])) or board[r][c] == "#":
            return False
        if board[r][c] == ".":
            return None
        return self.OPPOSITE[side] in self.SIDES[board[r][c]]

    def fits(self, board, r, c):
        return [
            piece
            for piece, sides in self.SIDES.items()
            if all(self.side(board, r, c, s) in (None, s in sides) for s in self.STEPS)
        ]

    def repairs(self):
        board = [list(row) for row in self.BOARD]
        rounds = []
        while True:
            found = []
            for r, row in enumerate(board):
                for c, char in enumerate(row):
                    if char == "." and len(fits := self.fits(board, r, c)) == 1:
                        found.append((r, c, fits[0]))
            if not found:
                return rounds
            for r, c, piece in found:
                board[r][c] = piece
            rounds.append(found)

    def char(self, char, center, color=WHITE):
        text = Text("E" + char, font=FONT, weight=WEIGHT, font_size=56, color=color)
        mark = text[1]
        return mark.shift(RIGHT * (center[0] - mark.get_x()) + UP * (center[1] - text[0].get_y()))

    def circuit(self):
        cells = [(0, 0)]
        side = "R"
        while True:
            dr, dc = self.STEPS[side]
            r, c = cells[-1][0] + dr, cells[-1][1] + dc
            if (r, c) == cells[0]:
                break
            cells.append((r, c))
            side = self.SIDES[self.CIRCUIT[r][c]].replace(self.OPPOSITE[side], "")
        path = VMobject(color=self.LOOP, stroke_width=12, stroke_opacity=0.55)
        path.set_points_as_corners([self.cell(*at) for at in [*cells, cells[0], cells[1]]])
        path.joint_type = LineJointType.ROUND
        return cells, path.set_z_index(-1)

    def collect(self, number, place):
        start = number.get_center()

        def update(mark, alpha):
            mark.move_to(start + (place - start) * alpha)
            mark.set_fill(opacity=max(0, 1 - alpha / 0.65))

        return UpdateFromAlphaFunc(number, update, run_time=0.6, rate_func=smooth)

    def score_tiles(self, marks, tiles):
        letters = {at: marks[at].copy() for at in tiles}
        scores = {(r, c): self.BASE[t] * (1 + r + 1000 * c) for (r, c), t in tiles.items()}
        numbers = {
            at: Text(str(score), font=FONT, weight=WEIGHT, font_size=20, color=WHITE)
            .move_to(self.cell(*at))
            .set_z_index(2)
            for at, score in scores.items()
        }
        place = RIGHT * self.PIECES_X + UP * self.RESULT_Y
        result = Text(
            str(sum(scores.values())), font=FONT, weight=WEIGHT, font_size=56, color=WHITE
        ).move_to(place)

        self.play(
            *(FadeOut(marks[at]) for at in tiles),
            FadeIn(*numbers.values()),
            run_time=0.7,
            rate_func=linear,
        )
        self.wait(0.7)
        self.play(
            *(self.collect(number, place) for number in numbers.values()),
            FadeIn(*letters.values(), run_time=0.6),
            Succession(Wait(0.3), FadeIn(result, run_time=0.4)),
        )
        self.remove(*numbers.values())
        marks.update(letters)
        self.wait(1.2)
        return result

    def corner(self, char, center):
        first, last = (self.DIRECTIONS[side] for side in self.SIDES[char])
        bend = self.RING_CELL * 0.22
        path = VMobject(color=self.LOOP, stroke_width=7)
        path.set_cap_style(CapStyleType.ROUND)
        path.start_new_path(center + first * self.ARM_Y[self.SIDES[char][0]])
        path.add_line_to(center + first * bend)
        path.add_quadratic_bezier_curve_to(center, center + last * bend)
        path.add_line_to(center + last * self.ARM_X)
        return path

    def explain_pieces(self, available):
        shown = {
            char: self.char(char, RIGHT * (n - 2.5) * self.RING_CELL)
            for n, char in enumerate(self.SIDES)
        }
        self.play(FadeIn(*shown.values()), run_time=0.5)
        self.wait(0.8)

        ring, shapes, moves = [], [], []
        for r, row in enumerate(self.RING):
            for c, char in enumerate(row):
                center = (RIGHT * (c - 1) + UP * (1 - r)) * self.RING_CELL
                if char == "#":
                    wall = self.char(char, center, MUTED)
                    continue
                letter = shown[char].copy()
                ring.append((char, letter))
                if char in "F7LJ":
                    shapes.append(self.corner(char, center))
                moves.append(letter.animate.move_to(self.char(char, center)))
        letters = [letter for _, letter in ring]
        corners = [letter for char, letter in ring if char in "F7LJ"]
        self.remove(*shown.values())
        self.play(*moves, FadeIn(wall), run_time=1)
        self.wait(0.7)

        self.play(FadeOut(*corners), FadeIn(*shapes), run_time=0.6)
        self.wait(1)
        self.play(FadeOut(*shapes), FadeIn(*corners), run_time=0.6)
        self.wait(0.4)

        edges = Square(3 * self.RING_CELL + 0.3, color=WHITE, stroke_width=6)
        self.play(Create(edges), run_time=0.8)
        self.play(*(m.animate.set_color(self.REPAIRED).scale(1.2) for m in corners), run_time=0.4)
        self.wait(1)

        self.play(
            FadeOut(edges, wall, run_time=0.4),
            *(Transform(letter, available[char].copy()) for char, letter in ring),
            run_time=1,
        )
        self.remove(*letters)
        self.add(*available.values())

    def construct(self):
        self.camera.background_color = BACKGROUND

        marks = {}
        for r, row in enumerate(self.BOARD):
            for c, char in enumerate(row):
                color = MUTED if char in ".#" else WHITE
                marks[r, c] = self.char(char, self.cell(r, c), color)
        available = {}
        for n, char in enumerate(self.SIDES):
            row, column = divmod(n, 2)
            center = RIGHT * (self.PIECES_X + (column - 0.5) * self.PIECES_GAP)
            available[char] = self.char(char, center + UP * (1 - row) * self.PIECES_GAP)

        self.explain_pieces(available)
        self.play(FadeIn(*marks.values()), run_time=0.5)
        self.wait(0.5)

        rounds = self.repairs()
        for found in rounds:
            moves = []
            for r, c, char in found:
                moving = available[char].copy().set_color(self.REPAIRED).set_z_index(1)
                moves.append(moving.animate.move_to(self.char(char, self.cell(r, c))))
                moves.append(FadeOut(marks[r, c]))
                marks[r, c] = moving
            self.play(*moves, run_time=1)
            self.wait(1)

        tiles = {
            (r, c): char
            for r, row in enumerate(self.BOARD)
            for c, char in enumerate(row)
            if char in self.SIDES
        }
        tiles |= {(r, c): char for found in rounds for r, c, char in found}
        self.play(*(marks[at].animate.set_color(WHITE) for at in tiles), run_time=0.4)
        self.wait(0.3)
        result = self.score_tiles(marks, tiles)

        repaired = {(r, c) for found in rounds for r, c, _ in found}
        missing = [
            (r, c)
            for r, row in enumerate(self.BOARD)
            for c, char in enumerate(row)
            if char == "." and (r, c) not in repaired
        ]
        fades = [FadeOut(result), *(FadeOut(marks[at]) for at in missing)]
        for r, c in missing:
            marks[r, c] = self.char(self.CIRCUIT[r][c], self.cell(r, c), self.MISSING)
            fades.append(FadeIn(marks[r, c]))
        self.play(*fades, run_time=0.5)
        self.wait(0.6)

        cells, path = self.circuit()
        self.play(*(marks[at].animate.set_color(WHITE) for at in cells), run_time=0.4)
        self.wait(0.3)
        self.play(Create(path), run_time=1.8, rate_func=linear)
        self.wait(0.6)
        self.play(FadeOut(path), run_time=0.3)
        self.wait(0.3)
        self.score_tiles(marks, {(r, c): self.CIRCUIT[r][c] for r, c in cells})
