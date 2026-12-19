"""01 · "Heap" is not the binary heap. It is a table stored as an unordered
pile of rows; PostgreSQL's default table access method is called heap.

Article: intro (naming) + "Where the rows go".
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("01_heap_not_a_heap", "what 'heap' means", number=1)

# left: the binary heap data structure
cx = -4.3
nodes = {0: (cx, 1.75, "1"), 1: (cx - 1.5, 0.45, "3"), 2: (cx + 1.5, 0.45, "2"),
         3: (cx - 2.25, -0.85, "7"), 4: (cx - 0.75, -0.85, "5"), 5: (cx + 0.75, -0.85, "4"), 6: (cx + 2.25, -0.85, "6")}
edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
R = 0.36
tree = []
for i, (x, y, v) in nodes.items():
    g = clip.box(2 * R, 2 * R, PANEL_HI, MUTED, 0.03, x=x, y=y, z=Z_TEXT, radius=R)
    clip.text(v, 0, 0, 0.3, WHITE, "center", "bold", z=0.1, parent=g)
    g.pop(0.35 + 0.12 * [0, 1, 1, 2, 2, 2, 2][i])
    tree.append(g)
lines = []
for a, b in edges:
    (x0, y0, _), (x1, y1, _) = nodes[a], nodes[b]
    d = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    ln = clip.line((x0 + ux * R, y0 + uy * R), (x1 - ux * R, y1 - uy * R), LINE, 0.035)
    ln.draw(0.45 + 0.12 * [0, 1, 1, 2, 2, 2, 2][a], 0.3)
    lines.append(ln)
l1 = clip.text("binary heap", cx, -1.85, 0.32, WHITE, "center", "bold")
l2 = clip.text("the data structure", cx, -2.3, 0.22, MUTED, "center")
l1.rise(1.2); l2.rise(1.3)

# the cross
t = 2.3
L = 4.6
for ang in (32, -32):
    a = math.radians(ang)
    b = clip.bar(L, 0.12, RED, x=cx - L / 2 * math.cos(a), y=0.45 - L / 2 * math.sin(a), z=Z_TOP)
    b.obj.rotation_euler[2] = a
    b.obj.scale.x = 0.001
    b.fade(t, 1.0, 0.05)
    b.scale_x(t, 1.0, 0.3, "out")
    t += 0.18
for g in tree:
    g.fade(2.6, 0.35, 0.4)
for ln in lines:
    ln.fade(2.6, 0.35, 0.4)
nt = clip.text("not this one", cx, -2.8, 0.24, RED, "center", "bold")
nt.rise(2.75)

# right: an unordered pile of rows
rows = ["(1, 'atom eve', 100)", "(2, 'invincible', 200)", "(3, 'omni-man', 300)", "(4, 'cecil', 400)",
        "(5, 'rex splode', 150)", "(6, 'dupli-kate', 90)", "(7, 'robot', 75)", "(8, 'monster girl', 60)",
        "(9, 'black samson', 120)"]
rnd = random.Random(7)
order = list(range(len(rows)))
rnd.shuffle(order)
px = 4.2
spots = [(px - 1.6, 1.55), (px + 1.3, 1.25), (px - 0.4, 0.75), (px + 1.7, 0.15), (px - 1.9, 0.25),
         (px + 0.2, -0.3), (px - 1.2, -0.95), (px + 1.5, -0.95), (px - 0.1, 1.85)]
t0 = 3.3
for k, i in enumerate(order):
    x, y = spots[k]
    w = clip.text_w(rows[i], 0.2) + 0.4
    g = clip.box(w, 0.46, PANEL_HI, LINE, 0.025, x=x, y=y + 2.2, z=Z_TEXT + 0.05 * k, radius=0.07)
    clip.text(rows[i], 0, 0, 0.2, WHITE, "center", "medium", z=0.05, parent=g)
    rot = rnd.uniform(-9, 9)
    g.obj.rotation_euler[2] = math.radians(rot + rnd.choice([-25, 25]))
    tk = t0 + 0.16 * k
    g.fade(tk, 1.0, 0.2)
    g.move(tk, y=y, dur=0.55, ease="back")
    g.rotate(tk, rot, 0.6, "out")
r1 = clip.text("heap", px, -1.85, 0.32, WHITE, "center", "bold")
r2 = clip.text("a table stored as an unordered pile of rows", px, -2.3, 0.22, MUTED, "center")
r1.rise(5.0); r2.rise(5.1)

# the access method
sql = clip.sql(6.0, "SELECT amname FROM pg_am WHERE amtype = 't';", y=-3.3, size=0.24)
res = clip.pill("heap", sql.x + sql.w + 0.3, -3.3, 0.26, GREEN, BG, align="left")
res.pop(sql.t_done + 0.3)
clip.note(sql.t_done + 0.5, "the default table access method", sql.x + sql.w + 0.45 + res.w, -3.3, 0.2, MUTED)

clip.finish(hold=2.0)
