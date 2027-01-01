from manim import *

from common import BACKGROUND, FONT, HIGHLIGHTS, MUTED, WEIGHT


class day_6(Scene):
    INPUT = ["7-8", "6-9,8", "1-4,6", "5-7,6,2", "9-2,4", "3-1", "8-3"]
    GRID = ["492", "165", "387"]
    COLORS = [*HIGHLIGHTS, "#4ade80", "#fb923c", "#a78bfa", "#60a5fa"]
    INPUT_TOP = 3.25
    INPUT_ROWS = 4
    LINE_PITCH = 0.56
    COLUMN_PITCH = 3.4
    GRID_TOP = -0.1
    GRID_PITCH = 1.3
    GRAPHS_X = [-4.5, 0, 4.5]
    BIG_PITCH = 2.7
    FINAL_PITCH = 1.65
    # (row, column), from the part 2 example
    KNOWN = {"1": "(11,20)", "2": "(10,22)", "3": "(12,20)"}

    def input_lines(self):
        lines = VGroup()
        for n, content in enumerate(self.INPUT):
            line = Text(content, font=FONT, weight=WEIGHT, font_size=40, color=WHITE)
            column, row = divmod(n, self.INPUT_ROWS)
            line.shift(
                RIGHT * column * self.COLUMN_PITCH
                + UP * (self.INPUT_TOP - row * self.LINE_PITCH)
                - line[0].get_center()
            )
            lines.add(line)
        return lines.set_x(0)

    def graph(self, grid, x):
        nodes = {}
        for r, row in enumerate(grid):
            for c, light in enumerate(row):
                node = Text(light, font=FONT, weight=WEIGHT, font_size=48, color=WHITE)
                nodes[light] = node.move_to(
                    RIGHT * (x + (c - 1) * self.GRID_PITCH)
                    + UP * (self.GRID_TOP - r * self.GRID_PITCH)
                )
        wires = []
        for content, color in zip(self.INPUT, self.COLORS):
            light, others = content.split("-")
            wires.append([
                Line(
                    nodes[light].get_center(),
                    nodes[other].get_center(),
                    buff=0.35,
                    color=color,
                    stroke_width=8,
                )
                for other in others.split(",")
            ])
        return nodes, wires

    def plot(self, sources, nodes, wires):
        self.play(*(TransformFromCopy(sources[c], node) for c, node in nodes.items()), run_time=0.5)
        self.play(*(Create(wire) for connections in wires for wire in connections), run_time=0.15)

    def board(self, texts, pitch, font_size):
        """The example square centered on screen, with any text in place of each light."""
        nodes = {}
        for r, row in enumerate(self.GRID):
            for c, light in enumerate(row):
                node = Text(
                    texts[light], font=FONT, weight=WEIGHT, font_size=font_size, color=WHITE
                )
                nodes[light] = node.move_to(RIGHT * (c - 1) * pitch + UP * (1 - r) * pitch)
        wires = {}
        for content in self.INPUT:
            light, others = content.split("-")
            for other in others.split(","):
                a, b = nodes[light], nodes[other]
                way = normalize(b.get_center() - a.get_center())
                reach = 0 if abs(way[0]) < 0.5 else 1
                gaps = [(m.height, m.width)[reach] / 2 + 0.16 for m in (a, b)]
                wires[light + other] = Line(
                    a.get_center() + way * gaps[0],
                    b.get_center() - way * gaps[1],
                    color=MUTED,
                    stroke_width=8,
                )
        return nodes, wires

    def become(self, old, new):
        """Turn one board into another, matching lights and wires."""
        return [
            ReplacementTransform(before[key], after[key])
            for before, after in zip(old, new)
            for key in after
        ]

    def keep_middle(self, graphs):
        """The outer squares slide away and fade. No colors from here on, only white and gray."""
        left, middle, right = graphs
        self.play(
            FadeOut(VGroup(*left[0].values(), *left[1]), shift=LEFT * 2.5),
            FadeOut(VGroup(*right[0].values(), *right[1]), shift=RIGHT * 2.5),
            *(wire.animate.set_color(MUTED) for wire in middle[1]),
            run_time=0.6,
        )
        self.wait(0.3)

    def explain_distance(self, board):
        """Lights become coordinates, and the wires around the middle get a distance of 1."""
        spots = {
            light: f"({r},{c})"
            for r, row in enumerate(self.GRID)
            for c, light in enumerate(row)
        }
        coordinates = self.board(spots, self.BIG_PITCH, 36)
        order = [light for row in self.GRID for light in row]
        self.play(
            LaggedStart(
                *(ReplacementTransform(board[0][x], coordinates[0][x]) for x in order),
                lag_ratio=0.15,
            ),
            *(ReplacementTransform(board[1][k], coordinates[1][k]) for k in board[1]),
            run_time=1,
        )
        self.wait(1)

        middle = self.GRID[1][1]
        near = {k: w for k, w in coordinates[1].items() if middle in k}
        ones = VGroup()
        for wire in near.values():
            one = Text("1", font=FONT, weight=WEIGHT, font_size=40, color=WHITE)
            flat = abs(wire.get_start()[1] - wire.get_end()[1]) < 0.01
            ones.add(one.next_to(wire, UP if flat else RIGHT, buff=0.15))
        self.play(
            *(w.animate.set_color(WHITE).set_stroke(width=12) for w in near.values()),
            run_time=0.4,
        )
        self.play(LaggedStart(*(FadeIn(o, scale=1.5) for o in ones), lag_ratio=0.4), run_time=2.4)
        self.wait(1.8)
        return coordinates, ones

    def unfinished_edges(self, nodes):
        """Wires leading out of the square to lights we don't know, two deep on the sides."""
        wires, dots = VGroup(), []

        def extend(light, way, steps, length):
            start, gap = nodes[light].get_center(), 0.4
            for _ in range(steps):
                end = start + way * length
                wires.add(Line(start + way * gap, end - way * 0.2, color=MUTED, stroke_width=8))
                dots.append(Dot(end, radius=0.09, color=MUTED))
                start, gap = end, 0.2

        for column, light in enumerate(self.GRID[0]):
            extend(light, UP, 1, self.FINAL_PITCH * 0.85)
            extend(self.GRID[2][column], DOWN, 1, self.FINAL_PITCH * 0.85)
        for row in self.GRID:
            extend(row[0], LEFT, 2, self.FINAL_PITCH)
            extend(row[2], RIGHT, 2, self.FINAL_PITCH)
        return wires, dots

    def show_part_two(self, board):
        coordinates, ones = self.explain_distance(board)

        lights = {light: light for row in self.GRID for light in row}
        square = self.board(lights, self.FINAL_PITCH, 48)
        self.play(FadeOut(ones, run_time=0.3), *self.become(coordinates, square), run_time=0.8)
        self.wait(0.4)

        self.play(*(node.animate.set_color(MUTED) for node in square[0].values()), run_time=0.3)
        for light, spot in self.KNOWN.items():
            node = square[0][light]
            label = Text(spot, font=FONT, weight=WEIGHT, font_size=22, color=WHITE)
            label.next_to(node.get_center(), RIGHT, buff=0.17).shift(DOWN * 0.4)
            lit = node.copy().set_color(WHITE)
            self.play(
                FadeIn(label, shift=RIGHT * 0.15, run_time=0.6),
                Succession(
                    Transform(node, lit.copy().scale(1.4), run_time=0.3),
                    Transform(node, lit, run_time=0.3),
                ),
            )
            self.wait(0.35)
        self.wait(0.4)

        wires, dots = self.unfinished_edges(square[0])
        self.play(*(Create(wire) for wire in wires), run_time=0.4)
        self.play(*(FadeIn(dot, scale=0.3) for dot in dots), run_time=0.25)
        self.wait(0.6)

        # the far left end of the top row
        top = square[0][self.GRID[0][0]].get_y()
        dot = min((d for d in dots if abs(d.get_y() - top) < 0.01), key=lambda d: d.get_x())
        target = Text("2026", font=FONT, weight=WEIGHT, font_size=48, color=WHITE)
        target.move_to(dot, aligned_edge=RIGHT)
        question = Text("(?,?)", font=FONT, weight=WEIGHT, font_size=32, color=WHITE)
        question.next_to(target, DOWN, buff=0.2)
        self.play(dot.animate.scale(2).set_color(WHITE), run_time=0.3)
        self.play(ReplacementTransform(dot, target), run_time=0.4)
        self.play(FadeIn(question, shift=DOWN * 0.15), run_time=0.35)
        self.wait(2.5)

    def construct(self):
        self.camera.background_color = BACKGROUND

        lines = self.input_lines()
        sources = {}
        for content, line in zip(self.INPUT, lines):
            for char, mark in zip(content, line):
                if char.isdigit():
                    sources.setdefault(char, mark)

        self.play(FadeIn(lines), run_time=0.5)
        self.wait(0.5)
        self.play(
            *(line.animate.set_color(color) for line, color in zip(lines, self.COLORS)),
            run_time=0.3,
        )
        self.wait(0.3)

        nodes, wires = self.graph(self.GRID, 0)
        drawn = [*nodes.values(), *(wire for connections in wires for wire in connections)]
        self.plot(sources, nodes, wires)
        self.wait(1)

        self.play(FadeOut(*drawn), run_time=0.4)
        self.wait(0.4)

        rotated = ["".join(column) for column in zip(*reversed(self.GRID))]
        mirrored = [row[::-1] for row in self.GRID]
        centers, others, drawn, graphs = [], [], [], []
        for grid, x in zip([rotated, self.GRID, mirrored], self.GRAPHS_X):
            nodes, wires = self.graph(grid, x)
            graphs.append((nodes, [wire for connections in wires for wire in connections]))
            middle = grid[1][1]
            centers.append(nodes[middle])
            others += [node for light, node in nodes.items() if light != middle]
            drawn += [*nodes.values(), *(wire for connections in wires for wire in connections)]
            self.plot(sources, nodes, wires)
            self.wait(0.3)
        self.wait(0.4)
        up = UP * (self.GRID_PITCH - self.GRID_TOP)
        self.play(FadeOut(lines), *(m.animate.shift(up) for m in drawn), run_time=0.6)
        self.wait(0.2)
        self.play(
            *(center.animate.scale(1.5) for center in centers),
            *(node.animate.set_color(MUTED) for node in others),
            run_time=0.4,
        )
        self.wait(1.2)

        self.play(
            *(center.animate.scale(1 / 1.5) for center in centers),
            *(node.animate.set_color(WHITE) for node in others),
            run_time=0.3,
        )
        self.keep_middle(graphs)

        nodes, wires = graphs[1]
        middle = self.GRID[1][1]
        question = Text("?", font=FONT, weight=WEIGHT, font_size=64, color=WHITE)
        question.move_to(nodes[middle])
        answer = nodes[middle].copy()
        self.play(ReplacementTransform(nodes[middle], question), run_time=0.4)
        self.wait(1.5)
        self.play(ReplacementTransform(question, answer), run_time=0.4)
        nodes[middle] = answer
        self.wait(0.3)

        big = self.board({x: x for row in self.GRID for x in row}, self.BIG_PITCH, 64)
        old_wires = dict(zip(big[1], wires))
        self.play(*self.become((nodes, old_wires), big), run_time=0.7)
        self.wait(0.6)
        self.show_part_two(big)
