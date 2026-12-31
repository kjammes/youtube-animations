"""01 · One question, two answers: where does a new row go?

Article: "One question, two answers". PostgreSQL: any heap page with room, and
every index points into the heap. InnoDB: its place in the primary key's B+
tree, and every other index points at the primary key.
"""
from animkit import *
from sideview import *

clip = Clip("01_one_question", "one question, two answers", number=1)
NAMES = {1: "atom eve", 2: "invincible", 3: "omni-man", 4: "rex splode", 5: "cecil", 6: "robot", 7: "dupli-kate",
         8: "monster girl"}
engines(clip, 0.2, y=2.45)
sql = clip.sql(0.25, "INSERT INTO accounts VALUES (4, 'rex splode', 400);", prompt="sql>")
t = sql.t_done + 0.2

TOP, PW = -0.35, 2.15
Y1 = 1.15                                   # indexes / root


def pages(cx, contents, label):
    out, chips = [], {}
    for i, ids in enumerate(contents):
        p = PageBox(clip, cx + (i - 1) * (PW + 0.2), TOP, PW, 3, ch=0.42, label=label % i if "%" in label else label)
        p.show(0.45 + 0.08 * i)
        out.append(p)
        for s, k in enumerate(ids):
            x, y = p.slot(s)
            c = chips[k] = Chip(clip, p.cw, p.ch, "%d %s" % (k, NAMES[k]), x, y)
            c.show(0.6 + 0.06 * s + 0.08 * i)
    return out, chips


H, hc = pages(L_CX, [[6, 2, 7], [5, 1], [3, 8]], "heap page %d")
L, lc = pages(R_CX, [[1, 2], [3, 5], [6, 7, 8]], "leaf page")
root = clip.box(1.5, 0.5, PANEL_HI, MUTED, 0.025, x=R_CX, y=Y1, radius=0.07)
clip.text("3 | 6", 0, 0, 0.22, WHITE, "center", "bold", z=0.1, parent=root)
root.show(0.6)
kids = []
for i, p in enumerate(L):
    ln = clip.line((R_CX + (i - 1) * 0.5, Y1 - 0.27), (p.cx, TOP + 0.03), MUTED, 0.022, z=Z_PANEL - 0.1)
    ln.draw(0.7 + 0.05 * i, 0.4)
    kids.append(ln)

clip.steps([
    (0.75, "a new row arrives. Where does it go?"),
    (t, "PostgreSQL: into the heap, on any page that has room"),
    (t + 2.3, "InnoDB: into the leaf page where its primary key belongs"),
    (t + 4.8, "every PostgreSQL index is separate and points into the heap"),
    (t + 7.0, "every other InnoDB index points at the primary key"),
])

# PostgreSQL: page 0 is full, page 1 has room
a = Chip(clip, H[0].cw, H[0].ch, "4 rex splode", L_CX, 1.7, z=Z_FX)
a.solid(0.0, RED, 0.01)
a.pop(t)
a.move(t + 0.55, x=H[0].cx, y=0.0, dur=0.4, ease="inout")
H[0].edge.tint(t + 0.9, RED, 0.12).tint(t + 1.25, LINE, 0.3)
clip.sfx(t + 0.95, "tick")
place(a, H[1], 2, t + 1.2, 0.5)
clip.sfx(t + 1.2, "whoosh")
H[1].edge.tint(t + 1.6, GREEN, 0.2)
va = clip.pill("any page with room", L_CX, -2.95, 0.22, GREEN, BG)
va.pop(t + 1.8, sfx="confirm")

# InnoDB: down the tree to the one place in key order
t2 = t + 2.3
b = Chip(clip, L[0].cw, L[0].ch, "4 rex splode", R_CX, 1.7, z=Z_FX)
b.solid(0.0, RED, 0.01)
b.pop(t2)
root.kids[1].tint(t2 + 0.45, RED, 0.2)
kids[1].tint(t2 + 0.7, RED, 0.2)
clip.sfx(t2 + 0.5, "tick")
place(lc[5], L[1], 2, t2 + 1.0, 0.35)
place(b, L[1], 1, t2 + 1.0, 0.55)
clip.sfx(t2 + 1.0, "whoosh")
L[1].edge.tint(t2 + 1.4, GREEN, 0.2)
vb = clip.pill("its place in key order: 3, 4, 5", R_CX, -2.95, 0.22, GREEN, BG)
vb.pop(t2 + 1.7, sfx="confirm")
root.kids[1].tint(t2 + 2.0, MUTED, 0.3)
kids[1].tint(t2 + 2.0, MUTED, 0.3)

# the indexes
t3 = t + 4.8
for i, (x, name) in enumerate([(L_CX - 1.8, "accounts_pkey"), (L_CX + 1.8, "accounts_owner_idx")]):
    g = clip.box(2.5, 0.5, PANEL_HI, BLUE, 0.025, x=x, y=Y1, radius=0.07)
    clip.text(name, 0, 0, 0.2, WHITE, "center", "medium", z=0.1, parent=g)
    g.pop(t3 + 0.1 + 0.15 * i)
    ar = clip.arrow((x, Y1 - 0.29), (x, TOP + 0.05), (0, -0.4), (0, 0.4), color=BLUE)
    ar.draw(t3 + 0.55 + 0.15 * i, 0.45)
t4 = t + 7.0
g = clip.box(1.6, 0.5, PANEL_HI, BLUE, 0.025, x=R_X1 - 0.82, y=Y1, radius=0.07)
clip.text("idx_owner", 0, 0, 0.2, WHITE, "center", "medium", z=0.1, parent=g)
g.pop(t4 + 0.1)
ar = clip.arrow((R_X1 - 1.66, Y1), (R_CX + 0.8, Y1), color=BLUE)
ar.draw(t4 + 0.5, 0.45)
n = clip.text("id", (R_X1 - 1.66 + R_CX + 0.8) / 2, Y1 + 0.22, 0.2, BLUE, "center", "bold")
n.rise(t4 + 0.7)

clip.finish(hold=2.2)
