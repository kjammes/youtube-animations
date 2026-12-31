"""13 · The primary key sets the size of every InnoDB secondary index.

Article: "Reading by another index" (6-byte TID against the whole primary key;
INT to CHAR(36) UUID took the same secondary index from 278 to 686 leaf pages).
Bar widths are to scale for TID, INT and CHAR(36).
"""
from animkit import *
from sideview import *

clip = Clip("13_entry_size", "how wide an index entry is", number=13)
engines(clip, 0.2, y=3.3, sub_left="accounts_owner_idx", sub_right="idx_owner")

key = clip.box(5.2, 0.6, PANEL_HI, MUTED, 0.03, x=0, y=2.45, z=Z_COVER, radius=0.1)
clip.text("primary key:", -2.35, 0, 0.24, MUTED, "left", "medium", z=0.1, parent=key)
kt = clip.text("INT", -0.95, 0, 0.26, WHITE, "left", "bold", z=0.1, parent=key)
key.show(0.35)

PX, PY, PH = 7.0, 1.75, 2.75
B = 0.065                                     # width of one byte
OW, TW, IW, UW = 0.8, 6 * B, 4 * B, 36 * B
N, RH = 10, 0.52


def panel(cx, t):
    b = clip.box(PX, PH, PANEL, LINE, 0.025, x=cx, y=PY - PH / 2, radius=0.1)
    b.show(t)
    return cx - PX / 2 + 0.15, PY - 0.33


def entry(x, y, w, label, color, t, full=None):
    g = Group(clip, x, y, Z_ROW, name=clip._name("entry"))
    clip.rect(OW, 0.38, DIM, x=0, y=0, z=0.0, parent=g, anchor="left")
    clip.text("owner", OW / 2, 0, 0.18, WHITE, "center", "medium", z=0.05, parent=g)
    g.p = clip.rect(full or w, 0.38, color, x=OW, y=0, z=0.01, parent=g, anchor="left")
    if full:
        g.p.obj.scale.x = w / full
    g.l = clip.text(label, OW + w / 2, 0, 0.17, BG, "center", "bold", z=0.06, parent=g)
    g.show(t)
    return g


lx, ly = panel(L_CX, 0.45)
rx, ry = panel(R_CX, 0.55)
LE = [entry(lx + (i % 5) * 1.35, ly - (i // 5) * RH, TW, "TID", BLUE, 0.7 + 0.04 * i) for i in range(N)]
RE = [entry(rx + (i % 5) * 1.35, ry - (i // 5) * RH, IW, "id", BLUE, 0.8 + 0.04 * i, full=UW) for i in range(N)]

t = 2.6
clip.steps([
    (0.6, "ten entries of the index on owner, primary key INT"),
    (t, "PostgreSQL adds a 6-byte TID. InnoDB adds the whole primary key."),
    (t + 2.4, "now make the primary key a CHAR(36) UUID"),
    (t + 5.0, "PostgreSQL: still 6 bytes. InnoDB: fewer entries fit on a page."),
    (t + 7.2, "measured on 200,000 rows: 278 leaf pages became 686"),
])
for gs, tt in ((LE, t + 0.3), (RE, t + 1.1)):
    clip.sfx(tt, "mark")
    for g in gs:
        g.p.tint(tt, WHITE, 0.15).tint(tt + 0.45, BLUE, 0.35)

u = t + 2.4
key.kids[1].tint(u + 0.1, RED, 0.2)
kt.swap(u + 0.2, "CHAR(36) UUID", RED)
for i, g in enumerate(RE):
    tt = u + 1.0 + 0.05 * (N - 1 - i)
    g.move(tt, x=rx + (i % 2) * 3.35, y=ry - (i // 2) * RH, dur=0.7, ease="inout")
    g.p.tint(tt, RED, 0.2)
    g.p.scale_x(tt + 0.1, 1.0, 0.7, "inout")
    g.l.fade(tt, 0.0, 0.15)
    n = clip.text("UUID, 36 characters", OW + UW / 2, 0, 0.17, BG, "center", "bold", z=0.06, parent=g)
    n.fade(tt + 0.7, 1.0, 0.25)
clip.sfx(u + 1.0, "whoosh")

v = t + 5.0
p1 = clip.pill("unchanged", L_CX, -0.35, 0.22, GREEN, BG)
p1.pop(v + 0.3, sfx="confirm")
for g in LE:
    g.p.tint(v + 0.3, GREEN, 0.3).tint(v + 1.1, BLUE, 0.4)
clip.note(t + 0.9, "key + 6 bytes, whatever the primary key is", L_CX, -1.75, 0.22, WHITE, "center")

# measured
w = t + 7.2
S = 4.4 / 686
clip.text("leaf pages of idx_owner", INX, -1.4, 0.2, MUTED, weight="medium").rise(1.0)
for j, (lab, n, col) in enumerate((("INT", 278, WHITE), ("UUID", 686, RED))):
    y = -1.9 - 0.62 * j
    w = 1.0 if j == 0 else t + 7.0             # the INT bar is there from the start
    clip.text(lab, INX, y, 0.22, WHITE, weight="medium").rise(w + 0.1 + 0.25 * j)
    b = clip.bar(n * S, 0.36, col, x=INX + 0.7, y=y)
    b.obj.scale.x = 0.001
    b.fade(w + 0.2 + 0.25 * j, 1.0, 0.05)
    b.scale_x(w + 0.2 + 0.25 * j, 1.0, 0.7, "inout")
    clip.text(str(n), INX + 0.7 + n * S + 0.15, y, 0.32, col, weight="bold").pop(w + 0.85 + 0.25 * j)
clip.finish(hold=2.2)
