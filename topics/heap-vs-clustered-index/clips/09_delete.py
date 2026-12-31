"""09 · Delete: both only mark. One mark against one per secondary index more.

Article: "Delete" (widget case: delete id 3). Nothing is freed until VACUUM or purge.
"""
from animkit import *
from sideview import *

clip = Clip("09_delete", "DELETE", number=9)
engines(clip, 0.2, y=2.5)
C = dict(size=0.24, row_h=0.38, pad=0.17)
hv, iv = views(clip, y=1.85, pg=dict(capacity=3, idx_capacity=3, cols=["lp", "xmin", "xmax", "id", "owner", "balance", "state"], **C),
               inno=dict(capacity=3, sec_capacity=3, undo=False, cols=["id", "trx_id", "owner", "balance", "state"], **C))
tp = Tally(clip, PGX, [("mark on the row", 0), ("in indexes", 0), ("bytes freed", 0)], y=-2.55).show(0.7)
ti = Tally(clip, INX, [("mark on the row", 0), ("in indexes", 0), ("bytes freed", 0)], y=-2.55).show(0.8)
sql = clip.sql(0.4, "DELETE FROM accounts WHERE id = 3;", prompt="sql>")
t = sql.t_done + 0.2
H, P, S = hv.heap, iv.primary, iv.sec

clip.steps([
    (0.7, "both databases only mark the row"),
    (t, "PostgreSQL sets xmax on the tuple. The indexes are not touched."),
    (t + 2.4, "InnoDB sets the delete mark on the row"),
    (t + 4.0, "and on its entry in every secondary index"),
    (t + 6.0, "a transaction that started earlier may still read the row"),
    (t + 8.2, "so no space is freed until VACUUM or purge"),
])
H.flash(t + 0.1, 3, hold=0.8)
H.set(t + 0.5, 3, "xmax", 751, RED)
tp.set(t + 0.6, 0, 1)
hv.set_state(t + 0.8, 3, "deleted")
H.tint_row(t + 1.0, 3, MUTED, 0.5, cols=["lp", "xmin", "id", "owner", "balance"])
hv.pkey.flash(t + 1.3, ("id", 3, 3), WHITE, 0.05, hold=0.6)
hv.oidx.flash(t + 1.3, ("owner", "omni-man", 3), WHITE, 0.05, hold=0.6)

u = t + 2.4
P.flash(u + 0.1, 3, hold=0.8)
P.set(u + 0.4, 3, "trx_id", 751, RED)
iv.delete_mark(u + 0.6, P, 3)
ti.set(u + 0.7, 0, 1)
v = t + 4.0
S.flash(v + 0.1, ("omni-man", 3), hold=0.8)
iv.delete_mark(v + 0.3, S, ("omni-man", 3))
ti.set(v + 0.5, 1, 1)

r = t + 6.0
for tab, cx in ((H, L_CX), (P, R_CX)):
    pl = clip.pill("earlier transaction", tab.x0 + tab.W - 0.05, -3.15, 0.19, BLUE, BG, align="right")
    pl.pop(r + 0.1)
    p1 = tab.row_right(3, dx=0.05)
    a = clip.arrow((tab.x0 + tab.W, -3.15), p1, (0.6, 0.0), (0.5, 0.0), color=BLUE)
    a.draw(r + 0.4, 0.5)
    tab.tint_row(r + 0.8, 3, WHITE, 0.3, cols=["id", "owner", "balance"])
    tab.flash(r + 0.8, 3, BLUE, 0.07, hold=None)

w = t + 8.2
for tl in (tp, ti):
    tl.nums[2].tint(w + 0.2, AMBER, 0.3)
    tl.labels[2].tint(w + 0.2, AMBER, 0.3)
clip.sfx(w + 0.2, "mark")
clip.finish(hold=2.4)
