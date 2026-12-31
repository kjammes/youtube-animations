"""20 · Internal nodes without rows: more children per page, a shorter tree,
and upper levels that fit in memory.

Article (B+ trees): "Searching always ends at a leaf" (the three gains). The
number of entries drawn per page is schematic.
"""
from animkit import *
from treeview import *

clip = Clip("20_separators_fit_more", "smaller internal nodes", number=20)
clip.steps([
    (0.4, "one internal page of each tree, the same size"),
    (1.8, "in a B-tree an entry carries its whole row"),
    (4.0, "a separator is only a key and a pointer: many more fit"),
    (6.6, "more children per page: a wider, shorter tree"),
    (8.8, "and the upper levels fit in memory"),
])
PW, PH, Y = 6.4, 1.5, 1.25
def page(cx, title, t):
    clip.text(title, cx - PW / 2, Y + PH / 2 + 0.62, 0.32, WHITE, weight="bold").rise(t)
    clip.text("internal page", cx - PW / 2, Y + PH / 2 + 0.25, 0.2, MUTED, weight="medium").rise(t + 0.05)
    b = clip.box(PW, PH, PANEL, MUTED, 0.03, x=cx, y=Y, radius=0.08)
    b.rise(t + 0.1, sfx="appear")
    return b
page(-3.75, "B-tree", 0.3)
page(3.75, "B+ tree", 0.5)
def kids(cx, n, w, t, color, gap):
    out = []
    for i in range(n):
        x = cx - PW / 2 + (i + 0.5) * PW / n
        l = clip.line((x, Y - PH / 2), (x, -0.55), color, 0.025); l.draw(t + gap * i, 0.25)
        b = clip.box(w, 0.5, PANEL, color, 0.025, x=x, y=-0.8, radius=0.05); b.rise(t + 0.1 + gap * i, dy=0.1, sfx="tick" if i % 2 == 0 else None)
        out.append((l, b))
    return out
# B-tree entries: key + row
n = 4
for i in range(n):
    w = PW / n - 0.12
    x = -3.75 - PW / 2 + (i + 0.5) * PW / n
    g = Group(clip, x, Y, Z_ROW)
    clip.rect(w, PH - 0.25, PANEL_HI, parent=g, z=0.0, radius=0.05)
    clip.rect(0.42, PH - 0.4, RED, x=-w / 2 + 0.28, parent=g, z=0.05, radius=0.04)
    clip.text("key", -w / 2 + 0.28, 0, 0.18, BG, "center", "bold", z=0.1, parent=g)
    clip.text("row", 0.22, 0, 0.26, WHITE, "center", "medium", z=0.1, parent=g)
    g.rise(1.9 + 0.18 * i, sfx="row")
# B+ entries: key + pointer
m = 16
for i in range(m):
    w = PW / m - 0.08
    x = 3.75 - PW / 2 + (i + 0.5) * PW / m
    r = clip.rect(w, PH - 0.25, BLUE, x=x, y=Y, z=Z_ROW, radius=0.04)
    r.fade(4.1 + 0.06 * i, 1.0, 0.15)
    clip.sfx(4.1 + 0.06 * i, "tick", 0.7)
clip.note(5.3, "keys and pointers only", 3.75 + PW / 2, Y + PH / 2 + 0.25, 0.2, BLUE, align="right")
A = kids(-3.75, 5, 0.9, 6.7, MUTED, 0.06)
B = kids(3.75, 17, 0.28, 6.9, MUTED, 0.04)
clip.note(7.3, "a few children", -3.75, -1.55, 0.26, WHITE, "center", "bold")
clip.note(7.9, "many children", 3.75, -1.55, 0.26, GREEN, "center", "bold")
# memory
mem = clip.outline(PW + 0.2, PH + 0.2, GREEN, 0.04, x=3.75, y=Y, z=Z_FX, radius=0.12)
mem.fade(8.9, 1.0, 0.3)
p = clip.pill("in memory", 3.75 + PW / 2, Y + PH / 2 + 0.66, 0.22, GREEN, BG, align="right"); p.pop(9.1, sfx="confirm")
r = clip.text("only the leaf is read from disk", 3.75, -2.35, 0.26, GREEN, "center", "bold"); r.rise(9.6, sfx="note")
clip.finish(hold=2.4)
