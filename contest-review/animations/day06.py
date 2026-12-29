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

        nodes, wires = self.graph(self.GRID, 0)
        placed = set()
        steps = list(zip(self.INPUT, lines, self.COLORS, wires))
        for batch in [*([step] for step in steps[: self.INPUT_ROWS]), steps[self.INPUT_ROWS :]]:
            lights = [c for content, *_ in batch for c in content if c.isdigit()]
            new = [c for c in dict.fromkeys(lights) if c not in placed]
            placed.update(new)
            self.play(
                *(line.animate.set_color(color) for _, line, color, _ in batch), run_time=0.2
            )
            self.wait(0.4)
            if new:
                moves = [TransformFromCopy(sources[c], nodes[c]) for c in new]
                self.play(*moves, run_time=0.4)
            self.play(
                *(Create(wire) for *_, connections in batch for wire in connections),
                run_time=0.15,
            )
            self.wait(0.15)
        self.wait(1)

        drawn = [*nodes.values(), *(wire for connections in wires for wire in connections)]
        self.play(FadeOut(*drawn), lines.animate.set_color(WHITE), run_time=0.4)
        self.wait(0.4)

        self.play(
            *(line.animate.set_color(color) for line, color in zip(lines, self.COLORS)),
            run_time=0.3,
        )
        self.wait(0.4)
        rotated = ["".join(column) for column in zip(*reversed(self.GRID))]
        mirrored = [row[::-1] for row in self.GRID]
        centers, others, drawn = [], [], []
        for grid, x in zip([self.GRID, rotated, mirrored], self.GRAPHS_X):
            nodes, wires = self.graph(grid, x)
            middle = grid[1][1]
            centers.append(nodes[middle])
            others += [node for light, node in nodes.items() if light != middle]
            drawn += [*nodes.values(), *(wire for connections in wires for wire in connections)]
            self.play(
                *(TransformFromCopy(sources[c], node) for c, node in nodes.items()), run_time=0.5
            )
            self.play(
                *(Create(wire) for connections in wires for wire in connections), run_time=0.15
            )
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
