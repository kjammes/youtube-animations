"""19 · Side by side: which engine does each operation cheaply.

Article: "Side by side" and "What each design is good at" ("Neither layout is
faster in general. Each is cheaper for some workloads").
"""
from animkit import *
from sideview import *

clip = Clip("19_scoreboard", "side by side", number=19)
ROWS = [  # operation, PostgreSQL, InnoDB, cheap side (0 / 1)
    ("insert, random keys", "the heap ignores the order", "a random leaf page every time", 0),
    ("update, indexed column", "an entry in every index", "one index changes", 1),
    ("update, primary key", "like any indexed column", "row moves, every secondary index changes", 0),
    ("delete", "mark the tuple", "mark the row and its index entries", 0),
    ("read by primary key", "index, then heap", "index only, the row is in it", 1),
    ("range by primary key", "one heap visit per row", "rows in order from the leaves", 1),
    ("read by another index", "index, then heap", "index, then the clustered index", 0),
    ("read the newest version", "may pass dead tuples", "no extra work", 1),
    ("rollback", "cheap", "costs as much as the changes", 0),
]
OX, RH, Y0 = -7.35, 0.615, 2.45
cxs = (OX + 3.25 + 2.65, OX + 3.25 + 5.3 + 0.2 + 3.0)
cws = (5.3, 6.0)
for x, w, name in ((cxs[0], cws[0], "PostgreSQL heap"), (cxs[1], cws[1], "InnoDB clustered index")):
    clip.text(name, x - w / 2 + 0.05, 3.15, 0.28, WHITE, weight="bold").rise(0.3)

t, DT = 1.5, 0.92
clip.steps([
    (0.5, "the same operations: which side does each one cheaply?"),
    (t, "writes: what an index entry holds decides"),
    (t + 4 * DT, "reads: the way from the index to the row decides"),
    (t + 7 * DT, "old versions: where they live decides"),
    (t + 9 * DT + 0.3, "neither is faster in general. Measure the workload you have."),
])
cells = []
for i, (op, a, b, _) in enumerate(ROWS):
    y = Y0 - i * RH
    clip.text(op, OX, y, 0.22, WHITE, weight="medium").rise(0.4 + 0.06 * i)
    row = []
    for j, body in enumerate((a, b)):
        g = clip.box(cws[j], 0.46, PANEL, LINE, 0.024, x=cxs[j], y=y, radius=0.07)
        clip.text(body, -cws[j] / 2 + 0.2, 0, 0.21, MUTED, "left", "medium", z=0.1, parent=g)
        g.show(0.45 + 0.06 * i + 0.05 * j)
        row.append(g)
    cells.append(row)
for i, (_, _, _, win) in enumerate(ROWS):
    tt = t + 0.35 + DT * i
    g = cells[i][win]
    clip.rect(cws[win] - 0.05, 0.41, GREEN, z=0.02, parent=g, radius=0.06).fade(tt, 0.08, 0.25)
    g.kids[1].tint(tt, GREEN, 0.2)
    g.kids[2].tint(tt, WHITE, 0.2)
    c = clip.text("✓", cws[win] / 2 - 0.3, 0, 0.26, GREEN, "center", "bold", z=0.12, parent=g)
    c.rise(tt + 0.05, 0.1, 0.3)
    clip.sfx(tt, "mark")
clip.sfx(t + 9 * DT + 0.5, "confirm")
clip.finish(end=t + 9 * DT + 3.4)
