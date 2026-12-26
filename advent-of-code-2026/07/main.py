import os
import z3
from pathlib import Path

lines = Path("input.txt").read_text().splitlines()

def getvariables(label: str) -> tuple[z3.ArithRef, z3.ArithRef]:
    return z3.Real(label+"_x"), z3.Real(label+"_y")

s = z3.Solver()

for line in lines:
    parts = line.split(" ")
    label = parts[0]

    x, y = getvariables(label)

    if parts[1] == "is" and parts[2] == "at":
        s.add(x == int(parts[3].split(",")[0]))
        s.add(y == int(parts[3].split(",")[1]))

    elif parts[1] == "is" and parts[2] == "between":
        m1x, m1y = getvariables(parts[3])
        m2x, m2y = getvariables(parts[5])

        s.add(x == (m1x + m2x)/2)
        s.add(y == (m1y + m2y)/2)
    else:
        lx, ly = getvariables(parts[4])
        dx, dy = int(parts[2].split(",")[0]), int(parts[2].split(",")[1])
        s.add(x == lx+int(dx))
        s.add(y == ly+int(dy))


s.check()
m = s.model()

x, y = getvariables("X")
print(m[x], m[y])

# s = z3.Solver()
# t1 = z3.Real("t")
# t2 = z3.Real("t")

# s.add(t1 == t2)
# print(s.check())