"""03 · Fan-out: about 1,000 children per internal page, about 150 rows per
leaf page, so three levels hold on the order of a hundred million rows.

Article: "The table is a B+ tree", last paragraph ("Holding rows changes the
fan-out ...").
"""
from cindex import *

clip = Clip("03_fan_out", "three levels, three page reads", number=3)
Y = [2.15, 0.35, -1.45]
X0, X1 = -4.4, 4.4

def level(k, t, name, sub, count, unit):
    a = clip.text(name, -7.25, Y[k] + 0.17, 0.24, WHITE, "left", "bold")
    b = clip.text(sub, -7.25, Y[k] - 0.2, 0.18, MUTED)
    c = clip.text(count, 7.25, Y[k] + 0.17, 0.32, WHITE, "right", "heavy")
    d = clip.text(unit, 7.25, Y[k] - 0.23, 0.18, MUTED, "right")
    for j, s in enumerate((a, b, c, d)):
        s.rise(t + 0.08 * j)
    return a, b, c, d

root = cell(clip, "", 0, Y[0], 1.25, 0.95)
ticks = [clip.bar(0.85, 0.06, MUTED, x=-0.42, y=0.27 - 0.18 * i, z=0.08, parent=root) for i in range(4)]
root.pop(0.3)
level(0, 0.4, "root page", "keys, page numbers", "1", "page")

def grid(n, frac):
    pitch = (X1 - X0) / n
    return [X0 + pitch * (i + 0.5) for i in range(n)], pitch * frac

mx, mw = grid(25, 0.8)
mids = []
t1 = 2.2
clip.sfx(t1, "whoosh")
wedge = [clip.line((s * 0.62, Y[0] - 0.5), (s * 4.4, Y[1] + 0.34), LINE, 0.025) for s in (-1, 1)]
for w in wedge:
    w.draw(t1, 0.5)
for i, x in enumerate(mx):
    g = cell(clip, "", 0.0, Y[1] + 0.5, mw, 0.5)
    g.fade(t1 + 0.1, 1.0, 0.3)
    g.move(t1 + 0.1 + 0.008 * i, x=x, y=Y[1], dur=0.7)
    mids.append(g)
level(1, t1 + 0.5, "internal pages", "keys, page numbers", "≈ 1,000", "pages")

lx, lw = grid(88, 0.72)
leaves = []
t2 = 4.3
clip.sfx(t2, "whoosh")
for i, x in enumerate(lx):
    r = clip.rect(lw, 0.42, GREEN, x=mx[min(24, i * 25 // 88)], y=Y[1] - 0.3, z=Z_PANEL, radius=0.015)
    r.fade(t2 + 0.004 * i, 0.55, 0.3)
    r.move(t2 + 0.004 * i, x=x, y=Y[2], dur=0.7)
    leaves.append(r)
level(2, t2 + 0.5, "leaf pages", "≈ 150 rows each", "≈ 1,000,000", "pages")

t3 = 6.6
clip.steps([
    (0.5, "an internal page holds only keys and page numbers"),
    (t1, "so with an integer key it has roughly 1,000 children"),
    (t2, "a leaf page holds whole rows: about 150 of 100 bytes"),
    (t3, "a lookup reads one page per level"),
    (t3 + 2.6, "three page reads, and it has the row"),
])
pm, pl = 16, 57
lit(root, t3 + 0.15, a=0.12); clip.sfx(t3 + 0.15, "tick")
a1 = clip.arrow((0.3, Y[0] - 0.5), (mx[pm], Y[1] + 0.3), (0, -0.5), (0, 0.5), color=RED, width=0.04)
a1.draw(t3 + 0.4, 0.4)
lit(mids[pm], t3 + 0.85, a=0.4); clip.sfx(t3 + 0.85, "tick")
a2 = clip.arrow((mx[pm], Y[1] - 0.28), (lx[pl], Y[2] + 0.26), (0, -0.5), (0, 0.5), color=RED, width=0.04)
a2.draw(t3 + 1.1, 0.4)
leaves[pl].tint(t3 + 1.55, RED, 0.15); leaves[pl].fade(t3 + 1.55, 1.0, 0.15); clip.sfx(t3 + 1.55, "tick")
for k, (x, y) in enumerate(((0.95, Y[0]), (mx[pm] + 0.42, Y[1] - 0.52), (lx[pl] + 0.42, Y[2] + 0.5))):
    clip.pill("read %d" % (k + 1), x, y, 0.18, RED, BG, align="left").pop(t3 + (0.2, 0.9, 1.6)[k], sfx=None)
t4 = t3 + 2.6
p = clip.pill("on the order of 100,000,000 rows", 0, -2.7, 0.3, GREEN, BG)
p.pop(t4 + 0.4, sfx="confirm")
clip.finish(hold=2.3)
