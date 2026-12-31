"""02 · What an index entry points at: a TID (where) or a primary key (which).

Article: "What an index entry points at". The row gets a new place in both
engines; the TID entries go stale, the primary key entry stays right.
"""
from animkit import *
from sideview import *

clip = Clip("02_index_entry", "what an index entry points at", number=2)
engines(clip, 0.2, y=3.3, sub_left="a physical address", sub_right="a logical address")

EY, TOP, PW = 2.0, 0.35, 3.25


def entry(x, w, title, key, val, t):
    g = clip.box(w, 0.58, PANEL, LINE, 0.025, x=x, y=EY, radius=0.08)
    clip.text(title, -w / 2 + 0.02, 0.5, 0.19, MUTED, "left", "medium", z=0.1, parent=g)
    clip.text(key, -w / 2 + 0.18, 0, 0.24, WHITE, "left", "medium", z=0.1, parent=g)
    g.val = clip.text(val, w / 2 - 0.18, 0, 0.26, BLUE, "right", "bold", z=0.1, parent=g)
    g.show(t)
    return g


e1 = entry(L_CX - 1.8, PW, "accounts_pkey", "2", "(0,2)", 0.35)
e2 = entry(L_CX + 1.8, PW, "accounts_owner_idx", "invincible", "(0,2)", 0.45)
e3 = entry(R_CX, PW, "idx_owner", "invincible", "2", 0.55)


def page(cx, label, rows, t, show=True):
    p = PageBox(clip, cx, TOP, PW, 3, ch=0.46, label=label, lsize=0.19)
    if show:
        p.show(t)
    cs = {}
    for s, (k, body) in enumerate(rows):
        x, y = p.slot(s)
        cs[k] = Chip(clip, p.cw, p.ch, body, x, y)
        cs[k].show(t + 0.1 + 0.06 * s)
    return p, cs


ROWS = [(1, "1 atom eve"), (2, "2 invincible"), (3, "3 omni-man")]
p0, c0 = page(L_CX - 1.8, "heap page 0", ROWS, 0.5)
p1, c1 = page(L_CX + 1.8, "heap page 1", [(7, "7 dupli-kate"), (6, "6 robot")], 0.6)
q0, d0 = page(R_CX - 1.8, "PRIMARY leaf page", ROWS, 0.7)
q1, _ = page(R_CX + 1.8, "new leaf page", [], 0, show=False)

t = 1.4
clip.steps([
    (0.6, "both indexes know about id 2, in different ways"),
    (t + 0.6, "PostgreSQL stores a TID: page 0, line pointer 2. 6 bytes."),
    (t + 2.9, "InnoDB stores the primary key: which row, not where it is"),
    (t + 5.2, "a new version on page 1: every index has to be told"),
    (t + 8.0, "a split moves the row: the entry is still right"),
])

# PostgreSQL: straight to the tuple
ta = t + 0.6
x2, y2 = p0.slot(1)
rx = p0.cx + p0.cw / 2 + 0.02
a1 = clip.arrow((L_CX - 0.45, EY - 0.33), (rx, y2), (0.0, -1.5), (0.5, 0.0), color=BLUE)
a2 = clip.arrow((L_CX + 0.45, EY - 0.33), (rx, y2), (0.0, -1.1), (0.55, 0.0), color=BLUE)
a1.draw(ta + 0.2, 0.5)
a2.draw(ta + 0.35, 0.5)
c0[2].outline(ta + 0.7, BLUE)
n1 = clip.note(ta + 0.9, "names a page: one read gets the tuple", L_CX, -2.45, 0.22, WHITE, "center")

# InnoDB: a second search
tb = t + 2.9
sp = clip.pill("search PRIMARY for 2", R_CX, 1.1, 0.2, BLUE, BG)
sp.pop(tb + 0.2)
l0 = clip.arrow((R_CX, EY - 0.33), (R_CX, 1.1 + 0.18), (0, -0.1), (0, 0.1), color=BLUE)
l0.draw(tb + 0.1, 0.25)
qx, qy = q0.slot(1)
b1 = clip.arrow((R_CX - 0.3, 1.1 - 0.17), (qx + q0.cw / 2 + 0.02, qy), (0.0, -0.8), (0.7, 0.0), color=BLUE)
b1.draw(tb + 0.55, 0.5)
d0[2].outline(tb + 0.95, BLUE)
n2 = clip.note(tb + 1.1, "a second search, by key, gets the row", R_CX, -2.45, 0.22, WHITE, "center")

# the row's new version lands on page 1
tc = t + 5.2
nx, ny = p1.slot(2)
v2 = Chip(clip, p1.cw, p1.ch, "2 invincible", x2, y2, z=Z_ROW + 0.1)
v2.solid(0.0, RED, 0.01)
v2.fade(tc + 0.1, 1.0, 0.15)
v2.move(tc + 0.25, x=nx, y=ny, dur=0.55, ease="inout")
clip.sfx(tc + 0.25, "whoosh")
c0[2].outline(tc + 0.5, AMBER, text=True)
for a, e in ((a1, e1), (a2, e2)):
    a.tint(tc + 0.7, AMBER, 0.3)
    e.val.tint(tc + 0.7, AMBER, 0.3)
for i, e in enumerate((e1, e2)):
    p = clip.pill("+ new entry (1,3)", e.x + PW / 2, EY + 0.52, 0.17, RED, BG, align="right")
    p.pop(tc + 1.2 + 0.18 * i)
n1.fade(tc + 1.0, 0.0, 0.2)
clip.note(tc + 1.35, "the old TID leads to the old version", L_CX, -2.45, 0.22, AMBER, "center")

# InnoDB: the page splits, the row moves, the entry does not change
td = t + 8.0
b1.unwind(td, 0.3)
q1.show(td + 0.1)
d0[2].solid(td + 0.2, RED, 0.2)
for k, s in [(2, 0), (3, 1)]:
    place(d0[k], q1, s, td + 0.35 + 0.05 * s, 0.55)
clip.sfx(td + 0.35, "whoosh")
rx2, ry2 = q1.slot(0)
b2 = clip.arrow((R_CX + 0.3, 1.1 - 0.17), (rx2 - q1.cw / 2 - 0.02, ry2), (0.0, -0.6), (-0.6, 0.0), color=GREEN)
b2.draw(td + 1.1, 0.45)
e3.kids[1].tint(td + 1.2, GREEN, 0.3)
e3.val.tint(td + 1.2, GREEN, 0.3)
n2.fade(td + 1.0, 0.0, 0.2)
clip.note(td + 1.4, "same entry, same key: nothing to update", R_CX, -2.45, 0.22, GREEN, "center", sfx="confirm")

clip.finish(hold=2.2)
