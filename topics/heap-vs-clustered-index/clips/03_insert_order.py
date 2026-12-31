"""03 · Insert id 5, then id 4: arrival order against key order.

Article: "Insert" (the widget case "Insert id 4 after id 5"). One entry in
every index against one in every secondary index; SELECT * without ORDER BY.
"""
from animkit import *
from sideview import *

clip = Clip("03_insert_order", "INSERT · arrival order vs key order", number=3)
engines(clip, 0.2, y=2.5)
C = dict(size=0.24, row_h=0.32, pad=0.34)
hv, iv = views(clip, y=1.85, pg=dict(capacity=5, idx_capacity=5, cols=["lp", "xmin", "id", "owner", "balance"], **C),
               inno=dict(capacity=5, sec_capacity=5, undo=False, cols=["id", "trx_id", "owner", "balance"], **C))
tp = Tally(clip, PGX, [("heap tuple", "0×"), ("index entry", "0×")], digits=2).show(0.7)
ti = Tally(clip, INX, [("row", "0×"), ("index entry", "0×")], digits=2).show(0.8)

s1 = clip.sql(0.3, "INSERT INTO accounts VALUES (5, 'cecil', 500);", prompt="sql>")
t = s1.t_done + 0.15


def pg_insert(t, lp, xid, i, owner, n):
    hv.add_heap((lp, xid, 0, "", i, owner, i * 100, "live"), t=t)
    tp.set(t + 0.2, 0, "%d×" % n, RED, 1.0)
    hv.pkey.add(("id", i, lp), [i, "(0,%d)" % lp], t=t + 0.55, slot=sum(1 for k in hv.pkey.order if k[1] < i))
    hv.oidx.add(("owner", owner, lp), [owner, "(0,%d)" % lp], t=t + 0.75,
                slot=sum(1 for k in hv.oidx.order if k[1] < owner))
    tp.set(t + 0.85, 1, "%d×" % (2 * n), RED, 1.0)


def inno_insert(t, xid, i, owner, n):
    iv.add_row((i, xid, "-", owner, i * 100, "live"), t=t)
    ti.set(t + 0.2, 0, "%d×" % n, RED, 1.0)
    iv.add_sec((owner, i), t=t + 0.6)
    ti.set(t + 0.7, 1, "%d×" % n, RED, 1.0)


pg_insert(t + 0.3, 4, 751, 5, "cecil", 1)
inno_insert(t + 1.5, 751, 5, "cecil", 1)

t2 = t + 3.0
s1.fade(t2 - 0.05, 0.0, 0.25)
s2 = clip.sql(t2 + 0.15, "INSERT INTO accounts VALUES (4, 'rex splode', 400);", prompt="sql>", type_cps=42)
u = s2.t_done + 0.1
pg_insert(u + 0.15, 5, 752, 4, "rex splode", 2)
inno_insert(u + 1.75, 752, 4, "rex splode", 2)

w = u + 3.9
clip.steps([
    (0.9, "insert id 5 first"),
    (t + 0.25, "both put 5 after 3. PostgreSQL also writes to both indexes."),
    (t2 + 0.2, "then insert id 4"),
    (u + 0.05, "the heap appends it: 4 sits after 5"),
    (u + 1.65, "InnoDB opens a gap: 4 goes between 3 and 5"),
    (w, "a SELECT * with no ORDER BY: arrival order vs key order"),
])
for k, (tab, keys) in enumerate(((hv.heap, [1, 2, 3, 4, 5]), (iv.primary, [1, 2, 3, 4, 5]))):
    for j, key in enumerate(keys):
        tab.flash(w + 0.25 + 0.16 * j, key, GREEN, 0.05, hold=None)
        if k == 0:
            clip.sfx(w + 0.25 + 0.16 * j, "tick")
o1 = clip.pill("1 2 3 5 4", L_X1 - 0.15, TALLY_Y, 0.22, GREEN, BG, align="right")
o2 = clip.pill("1 2 3 4 5", R_X1 - 0.05, TALLY_Y, 0.22, GREEN, BG, align="right")
o1.pop(w + 1.1)
o2.pop(w + 1.2)
clip.finish(hold=1.7)
