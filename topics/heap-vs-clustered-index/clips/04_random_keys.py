"""04 · Random primary keys: the heap ignores them, the clustered index does not.

Article: "Insert" (random primary keys, 520 against 723 leaf pages). Each
insert hits another leaf page, and a split moves whole rows in InnoDB, but
only a key and a 6-byte TID in accounts_pkey.
"""
from animkit import *
from sideview import *

clip = Clip("04_random_keys", "random primary keys", number=4)
engines(clip, 0.2, y=3.3, sub_left="the heap ignores key order", sub_right="the key decides the page")

NEW = [75, 11, 50]
LEAVES = [[8, 15, 21], [30, 42, 57, 63], [70, 81]]


# --- PostgreSQL: heap on top, accounts_pkey below ---------------------------
HW = 2.15
clip.text("heap", L_X0 + 0.04, 2.7, 0.22, WHITE, weight="bold").show(0.35)
clip.text("whole rows", L_X0 + 0.7, 2.7, 0.19, MUTED).show(0.35)
heap = [PageBox(clip, L_CX + (i - 1) * (HW + 0.2), 2.4, HW, 4, ch=0.36, gap=0.07) for i in range(3)]
old = [[42, 8, 70, 21], [63, 15, 81, 30], [57]]
for i, p in enumerate(heap):
    p.show(0.4 + 0.06 * i)
    for s, k in enumerate(old[i]):
        x, y = p.slot(s)
        Chip(clip, p.cw, p.ch, str(k), x, y, tail="row").show(0.5 + 0.05 * s + 0.06 * i)
clip.text("accounts_pkey", L_X0 + 0.04, -0.15, 0.22, WHITE, weight="bold").show(0.45)
clip.text("key + 6-byte TID", L_X0 + 1.45, -0.15, 0.19, MUTED).show(0.45)
KW = 1.0


def leafrow(top, w, ch, gap, x0, pitch, tail, t, size):
    """Three leaf pages with an empty place for a fourth."""
    ps, cs = [], {}
    for i, keys in enumerate(LEAVES):
        p = PageBox(clip, x0 + i * pitch, top, w, 4, ch=ch, gap=gap)
        p.show(t + 0.06 * i)
        ps.append(p)
        for s, k in enumerate(keys):
            x, y = p.slot(s)
            cs[k] = Chip(clip, p.cw, p.ch, str(k), x, y, tail=tail, size=size)
            cs[k].show(t + 0.1 + 0.05 * s + 0.06 * i)
    return ps, cs


kp, kc = leafrow(-0.45, KW, 0.26, 0.06, L_X0 + 0.58, 1.2, None, 0.5, 0.18)
clip.text("PRIMARY leaf pages", R_X0 + 0.04, 2.7, 0.22, WHITE, weight="bold").show(0.45)
clip.text("whole rows", R_X0 + 1.95, 2.7, 0.19, MUTED).show(0.45)
RW = 1.62
rp, rc = leafrow(2.4, RW, 0.36, 0.07, R_X0 + 0.83, 1.79, "row", 0.55, 0.2)

t = 1.5
clip.steps([
    (0.6, "the next keys come in random order: 75, 11, 50"),
    (t + 0.3, "the heap appends each row, whatever its key"),
    (t + 2.4, "InnoDB: every insert lands on a random leaf page"),
    (t + 5.0, "a full page splits, and about half its whole rows move"),
    (t + 7.2, "accounts_pkey splits too, but moves only keys and TIDs"),
    (t + 9.2, "200,000 rows: 520 leaf pages in key order, 723 in random order"),
])

# heap: append, append, append
for j, k in enumerate(NEW):
    tt = t + 0.4 + 0.5 * j
    x, y = heap[2].slot(1 + j)
    c = Chip(clip, heap[2].cw, heap[2].ch, str(k), x + 0.4, y, tail="row", z=Z_ROW + 0.1)
    c.solid(0.0, RED, 0.01)
    c.fade(tt, 1.0, 0.15)
    c.move(tt, x=x, dur=0.35)
    clip.sfx(tt, "row")
    c.plain(tt + 1.0)


def ins(chips, p, slot, k, tt, tail, size, shift=()):
    for kk, s in shift:
        place(chips[kk], p, s, tt, 0.3)
    x, y = p.slot(slot)
    c = chips[k] = Chip(clip, p.cw, p.ch, str(k), x, y + 0.6, tail=tail, size=size, z=Z_ROW + 0.2)
    c.solid(0.0, RED, 0.01)
    c.fade(tt, 1.0, 0.12)
    c.move(tt, y=y, dur=0.35)
    clip.sfx(tt, "row")
    p.edge.tint(tt, RED, 0.15).tint(tt + 0.8, LINE, 0.3)
    return c


def split(ps, chips, x3, t0, tail, size, label=None):
    """50 belongs on page 1, which is full: 57 and 63 move to a new page to its right."""
    p = ps[1]
    p.edge.tint(t0, RED, 0.15)
    ps[2].slide(t0 + 0.2, x3, 0.4)
    for k in (70, 75, 81):
        chips[k].move(t0 + 0.2, x=x3, dur=0.4, ease="inout")
    n = PageBox(clip, p.cx + (x3 - p.cx) / 2, p.top, p.w, 4, ch=p.ch, gap=p.gap)
    n.show(t0 + 0.5)
    for s, k in enumerate((57, 63)):
        chips[k].outline(t0 + 0.2, RED)
        place(chips[k], n, s, t0 + 0.65, 0.5)
    clip.sfx(t0 + 0.65, "whoosh")
    x, y = p.slot(2)
    c = chips[50] = Chip(clip, p.cw, p.ch, "50", x, y + 0.6, tail=tail, size=size, z=Z_ROW + 0.2)
    c.solid(0.0, RED, 0.01)
    c.fade(t0 + 1.1, 1.0, 0.12)
    c.move(t0 + 1.1, y=y, dur=0.35)
    clip.sfx(t0 + 1.1, "row")
    p.edge.tint(t0 + 1.5, LINE, 0.4)
    return n


# the two easy inserts, InnoDB first, accounts_pkey alongside
for ps, cs, tail, size, dt in ((rp, rc, "row", 0.2, 0.0), (kp, kc, None, 0.18, 0.15)):
    a = ins(cs, ps[2], 1, 75, t + 2.5 + dt, tail, size, [(81, 2)])
    b = ins(cs, ps[0], 1, 11, t + 3.4 + dt, tail, size, [(15, 2), (21, 3)])
    a.plain(t + 3.6 + dt)
    b.plain(t + 4.5 + dt)

split(rp, rc, R_X0 + 0.83 + 3 * 1.79, t + 5.0, "row", 0.2)
split(kp, kc, L_X0 + 0.58 + 3 * 1.2, t + 7.2, None, 0.18)
m = clip.pill("2 small entries moved", L_X1 - 0.35, -1.2, 0.2, PANEL_HI, GREEN, align="right")
m.pop(t + 8.4)
m2 = clip.pill("2 whole rows moved", R_X0 + 3.5, 0.15, 0.2, PANEL_HI, RED)
m2.pop(t + 6.3)

# measured: 520 against 723 leaf pages
tm = t + 9.2
S = 4.6 / 723
clip.text("leaf pages, 200,000 rows (measured)", R_X0 + 0.04, -0.6, 0.2, MUTED).rise(tm)
for j, (lab, n, col) in enumerate((("key order", 520, WHITE), ("random", 723, RED))):
    y = -1.15 - 0.7 * j
    clip.text(lab, R_X0 + 0.04, y, 0.21, WHITE, weight="medium").rise(tm + 0.1 + 0.2 * j)
    b = clip.bar(n * S, 0.36, col, x=R_X0 + 1.2, y=y)
    b.obj.scale.x = 0.001
    b.fade(tm + 0.15 + 0.2 * j, 1.0, 0.05)
    b.scale_x(tm + 0.15 + 0.2 * j, 1.0, 0.7, "inout")
    v = clip.text(str(n), R_X0 + 1.2 + n * S + 0.15, y, 0.3, col, weight="bold")
    v.pop(tm + 0.75 + 0.2 * j)

clip.finish(hold=2.0)
