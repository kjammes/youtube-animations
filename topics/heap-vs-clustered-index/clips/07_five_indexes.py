"""07 · Index count multiplies PostgreSQL's update cost: 5 index writes against 1.

Article: "Update" ("On a table with five indexes, an update to one indexed
column writes five index entries in PostgreSQL and changes one index in
InnoDB. PostgreSQL's way out is the HOT update").
"""
from animkit import *
from sideview import *

clip = Clip("07_five_indexes", "UPDATE · a table with five indexes", number=7)
engines(clip, 0.2, y=3.3)
NAMES = ["primary key", "index 2", "index 3", "index 4", "index 5"]
IY, RY, BW = 2.3, 0.35, 1.28
CHG = 2                                       # the changed column is in index 3


def half(cx, t, row_label):
    boxes = []
    for i, n in enumerate(NAMES):
        x = cx + (i - 2) * (BW + 0.13)
        b = clip.box(BW, 0.62, PANEL, LINE, 0.028, x=x, y=IY, radius=0.08)
        clip.text(n, 0, 0, 0.19, WHITE, "center", "medium", z=0.1, parent=b)
        b.show(t + 0.07 * i)
        boxes.append(b)
    clip.text(row_label, cx - 3.45, RY + 0.42, 0.19, MUTED, weight="medium").show(t + 0.3)
    return boxes


L, R = half(L_CX, 0.35, "heap"), half(R_CX, 0.5, "PRIMARY, the table")
RW = 2.6
old = Chip(clip, RW, 0.5, "row", L_CX - 1.8, RY, size=0.22, tail="row")
row = Chip(clip, RW, 0.5, "row", R_CX, RY, size=0.22, tail="row")
old.show(0.7)
row.show(0.8)


def links(cx_from, boxes, color, t=None, idx=range(5), gap=0.09, dur=0.4, head=False):
    out = []
    for n, i in enumerate(idx):
        b = boxes[i]
        p0, p1 = (b.x, IY - 0.34), (cx_from + (i - 2) * 0.38, RY + 0.3)
        a = clip.arrow(p0, p1, (0, -0.6), (0, 0.6), color=color, width=0.032, head=0.13)
        a.draw(t + gap * n, dur, sfx="draw" if n == 0 else None)
        out.append(a)
    return out


ol = links(old.x, L, DIM, 0.9)
rl = links(R_CX, R, DIM, 1.0)


def result(cx, y, label, t0):
    clip.text(label, cx - 3.45, y, 0.21, MUTED, weight="medium").show(t0)
    n = clip.text("·", cx + 1.0, y, 0.55, DIM, "right", "bold")
    n.show(t0)
    s = clip.text("index writes", cx + 1.2, y, 0.2, MUTED)
    s.show(t0)
    return n


Y1, Y2 = -1.55, -2.55
rl1, rr1 = (result(cx, Y1, "column in index 3", 0.9) for cx in (L_CX, R_CX))
rl2, rr2 = (result(cx, Y2, "column in no index", 1.0) for cx in (L_CX, R_CX))

t = 1.9
clip.steps([
    (0.6, "the same table with five indexes, in both databases"),
    (t, "update a column that only index 3 contains"),
    (t + 0.0 + 2.0, "PostgreSQL: the new tuple has a new TID, so all five get an entry"),
    (t + 4.5, "InnoDB: the row stays put, so only index 3 changes"),
    (t + 6.7, "now a column no index contains: the HOT update is the way out"),
])

# the changed column
for bs in (L, R):
    bs[CHG].kids[1].tint(t + 0.2, WHITE, 0.25)
row.outline(t + 0.2, WHITE)
clip.sfx(t + 0.2, "mark")

# PostgreSQL: a new tuple, five new entries
ta = t + 1.0
new = Chip(clip, RW, 0.5, "new tuple", L_CX - 1.8, RY, size=0.22, tail="row", z=Z_ROW + 0.1)
new.solid(0.0, RED, 0.01)
new.fade(ta, 1.0, 0.15)
new.move(ta + 0.1, x=L_CX + 1.7, dur=0.5, ease="inout")
clip.sfx(ta + 0.1, "whoosh")
old.outline(ta + 0.6, AMBER, text=True)
tb = t + 2.2
for a in ol:
    a.fade(tb - 0.1, 0.0, 0.3)
nl = links(new.x, L, RED, tb + 0.1, gap=0.28)
num = rl1
for i in range(5):
    L[i].kids[1].tint(tb + 0.1 + 0.28 * i, RED, 0.2)
    num = num.swap(tb + 0.3 + 0.28 * i, str(i + 1), RED, dur=0.22)

# InnoDB: in place, one index
tc = t + 4.5
row.solid(tc + 0.2, RED, 0.2)
row.plain(tc + 1.0, edge=GREEN)
R[CHG].kids[1].tint(tc + 0.8, RED, 0.2)
rl[CHG].tint(tc + 0.8, RED, 0.2)
rr1 = rr1.swap(tc + 1.1, "1", GREEN, dur=0.3)

# no index contains it: zero in both. The entries keep leading to the first tuple of the HOT chain.
td = t + 6.7
for a in nl:
    a.tint(td, DIM, 0.3)
rl[CHG].tint(td, DIM, 0.3)
for bs in (L, R):
    for b in bs:
        b.kids[1].tint(td, LINE, 0.3)
old.hide(td, 0.3)
new.plain(td + 0.05)
new.txt = new.txt.swap(td + 0.05, "row", WHITE, sfx=None)
n3 = Chip(clip, RW, 0.5, "new tuple", L_CX + 1.7, RY, size=0.22, tail="row", z=Z_ROW + 0.2)
new.edge.tint(td + 0.5, AMBER, 0.25)
new.txt.tint(td + 0.5, AMBER, 0.25)
n3.solid(0.0, RED, 0.01)
n3.fade(td + 0.6, 1.0, 0.15)
n3.move(td + 0.7, x=L_CX - 1.7, dur=0.5, ease="inout")
clip.sfx(td + 0.7, "whoosh")
hc = clip.arrow((new.x - RW / 2 - 0.04, RY), (n3.x + RW / 2 + 0.04, RY), color=RED)
hc.draw(td + 1.15, 0.35)
hp = clip.pill("HOT, if the page has room", L_CX, RY - 0.62, 0.19, GREEN, BG)
hp.pop(td + 1.2, sfx="confirm")
rl2 = rl2.swap(td + 1.4, "0", GREEN, dur=0.3)
row.solid(td + 1.6, RED, 0.2)
row.plain(td + 2.2, edge=GREEN)
ip = clip.pill("in place", R_CX, RY - 0.62, 0.19, GREEN, BG)
ip.pop(td + 1.9)
rr2 = rr2.swap(td + 2.0, "0", GREEN, dur=0.3)

clip.finish(hold=2.0)
