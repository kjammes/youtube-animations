"""12 · Read by another index: one hop to the heap against a second descent.

Article: "Reading by another index" (widget case: find id 2 by its owner).
"""
from animkit import *
from sideview import *

clip = Clip("12_read_other_index", "reading by another index", number=12)
engines(clip, 0.2, y=2.5)
sql = clip.sql(0.3, "SELECT * FROM accounts WHERE owner = 'invincible';", prompt="sql>")
t = sql.t_done + 0.15
NAMES = {1: "atom eve", 2: "invincible", 3: "omni-man", 4: "rex splode", 5: "cecil", 6: "robot", 7: "dupli-kate",
         8: "monster girl"}
W, PITCH, RY, LY, TOP2 = 2.15, 2.32, 1.72, 0.75, -1.0


def tree(cx, x0, title, entry, t0):
    """An index on owner: a root and three leaves; the middle one holds the entry."""
    clip.text(title, x0, 2.02, 0.2, WHITE, weight="bold").show(t0)
    r = clip.box(1.3, 0.4, PANEL_HI, MUTED, 0.025, x=cx, y=RY, radius=0.07)
    clip.text("root", 0, 0, 0.18, WHITE, "center", "medium", z=0.1, parent=r)
    r.show(t0)
    ls, ln = [], []
    for i, body in enumerate(["atom eve …", entry, "omni-man …"]):
        c = Chip(clip, W, 0.48, body, cx + (i - 1) * PITCH, LY, size=0.19, align="center", color=WHITE if i == 1 else MUTED)
        c.show(t0 + 0.08 * i)
        ls.append(c)
        l = clip.line((cx + (i - 1) * 0.4, RY - 0.22), (c.x, LY + 0.26), MUTED, 0.022, z=Z_PANEL - 0.1)
        l.draw(t0 + 0.15, 0.3)
        ln.append(l)
    return r, ls, ln


def pages(cx, contents, t0, label):
    out, cs = [], {}
    for i, ids in enumerate(contents):
        p = PageBox(clip, cx + (i - 1) * PITCH, TOP2, W, 3, ch=0.36, gap=0.06, pad=0.11, label=label and label % i)
        p.show(t0 + 0.06 * i)
        out.append(p)
        for s, k in enumerate(ids):
            x, y = p.slot(s)
            cs[k] = Chip(clip, p.cw, p.ch, "%d %s" % (k, NAMES[k]), x, y, size=0.18)
            cs[k].show(t0 + 0.06 * i + 0.04 * s)
    return out, cs


r1, l1, n1 = tree(L_CX, PGX, "accounts_owner_idx", "invincible (0,2)", 0.4)
hp, hc = pages(L_CX, [[6, 2, 7], [5, 1, 4], [3, 8]], 0.6, "heap page %d")
r2, l2, n2 = tree(R_CX, INX, "idx_owner", "invincible 2", 0.5)
pp, pc = pages(R_CX, [[1, 2, 3], [4, 5, 6], [7, 8]], 0.7, None)
clip.text("PRIMARY", INX, 0.12, 0.2, WHITE, weight="bold").show(0.6)
R2Y = -0.12
r3 = clip.box(1.3, 0.4, PANEL_HI, MUTED, 0.025, x=R_CX, y=R2Y, radius=0.07)
clip.text("4 | 7", 0, 0, 0.18, WHITE, "center", "medium", z=0.1, parent=r3)
r3.show(0.7)
n3 = []
for i, p in enumerate(pp):
    l = clip.line((R_CX + (i - 1) * 0.4, R2Y - 0.22), (p.cx, TOP2 + 0.03), MUTED, 0.022, z=Z_PANEL - 0.1)
    l.draw(0.8, 0.3)
    n3.append(l)
tp = Tally(clip, PGX, [("index search", "0×"), ("heap page", "0×")], digits=2, y=-3.15).show(0.8)
ti = Tally(clip, INX, [("index search", "0×")], digits=2, y=-3.15).show(0.9)

clip.steps([
    (0.6, "find a row by its owner"),
    (t, "PostgreSQL searches the index and gets a TID"),
    (t + 1.8, "the TID names a page: one hop to the tuple"),
    (t + 3.7, "InnoDB searches idx_owner and gets a primary key, 2"),
    (t + 5.5, "so it searches a second tree, the clustered index"),
    (t + 7.9, "its upper levels are in memory, so usually one more page read"),
])


def go(dot, t0, x, y, dur=0.35):
    dot.move(t0, x=x, y=y, dur=dur, ease="inout")
    clip.sfx(t0 + dur, "tick")


def search(cx, r, leaf, line, t0):
    d = clip.disc(0.11, RED, x=cx, y=RY + 0.32, z=Z_FX + 0.3)
    d.fade(t0, 1.0, 0.15)
    go(d, t0 + 0.15, cx, RY + 0.2, 0.2)
    r.kids[1].tint(t0 + 0.3, RED, 0.15)
    line.tint(t0 + 0.45, RED, 0.15)
    go(d, t0 + 0.5, leaf.x, LY + 0.24)
    leaf.outline(t0 + 0.8, RED)
    return d


# PostgreSQL
d1 = search(L_CX, r1, l1[1], n1[1], t + 0.2)
tp.set(t + 1.0, 0, "1×", RED, 1.0)
u = t + 1.8
x, y = hp[0].slot(1)
a = clip.arrow((l1[1].x - 0.93, LY - 0.26), (x + hp[0].cw / 2 + 0.03, y), (0, -1.3), (0.32, 0.0), color=BLUE)
a.draw(u + 0.2, 0.55)
d1.fade(u + 0.1, 0.0, 0.2)
hc[2].solid(u + 0.7, GREEN, 0.2)
hp[0].edge.tint(u + 0.7, GREEN, 0.2)
clip.sfx(u + 0.7, "confirm")
tp.set(u + 0.8, 1, "1×", RED, 1.0)

# InnoDB
v = t + 3.7
d2 = search(R_CX, r2, l2[1], n2[1], v + 0.2)
ti.set(v + 1.0, 0, "1×", RED, 1.0)
w = t + 5.5
a2 = clip.arrow((R_CX, LY - 0.26), (R_CX, R2Y + 0.23), (0, -0.15), (0, 0.15), color=BLUE)
a2.draw(w + 0.1, 0.35)
d2.move(w + 0.1, y=R2Y + 0.2, dur=0.4, ease="inout")
clip.sfx(w + 0.5, "tick")
r3.kids[1].tint(w + 0.5, RED, 0.15)
n3[0].tint(w + 0.7, RED, 0.15)
x, y = pp[0].slot(1)
d2.move(w + 0.75, x=pp[0].cx, y=TOP2, dur=0.4, ease="inout")
d2.fade(w + 1.25, 0.0, 0.2)
pc[2].solid(w + 1.25, GREEN, 0.2)
pp[0].edge.tint(w + 1.25, GREEN, 0.2)
clip.sfx(w + 1.25, "confirm")
ti.set(w + 1.35, 0, "2×", RED)

z = t + 7.9
r3.kids[1].tint(z + 0.2, DIM, 0.3)
n3[0].tint(z + 0.2, DIM, 0.3)
m = clip.pill("in memory", R_CX + 1.5, R2Y, 0.18, PANEL_HI, WHITE)
m.pop(z + 0.3)
clip.note(z + 0.7, "+ 1 page read, for every row found", INX + 2.2, -3.15, 0.2, RED)
clip.finish(hold=2.2)
