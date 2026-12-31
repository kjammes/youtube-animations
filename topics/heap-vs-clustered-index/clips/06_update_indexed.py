"""06 · Update an indexed column: every index gets an entry against one index.

Article: "Update" (widget case: update the owner of id 2). accounts_pkey gets
an entry even though id did not change; InnoDB leaves the primary key alone.
"""
from animkit import *
from sideview import *

clip = Clip("06_update_indexed", "UPDATE · an indexed column", number=6)
engines(clip, 0.2, y=2.5)
C = dict(size=0.24, row_h=0.36, pad=0.2)
hv, iv = views(clip, y=1.85, pg=dict(cols=["lp", "xmin", "xmax", "id", "owner", "balance", "state"], **C),
               inno=dict(undo=False, cols=["id", "trx_id", "owner", "balance", "state"], **C))
tp = Tally(clip, PGX, [("index entries written", 0)]).show(0.7)
ti = Tally(clip, INX, [("index changed", 0)]).show(0.8)
sql = clip.sql(0.4, "UPDATE accounts SET owner = 'mark grayson' WHERE id = 2;", prompt="sql>")
t = sql.t_done + 0.2

clip.steps([
    (0.7, "owner is in one index"),
    (t, "PostgreSQL: a new tuple at (0,4). The old one stays."),
    (t + 2.0, "accounts_pkey gets an entry too, although id did not change"),
    (t + 4.2, "InnoDB: the row changes in place, still at primary key 2"),
    (t + 6.0, "only idx_owner: delete-mark the old entry, add a new one"),
    (t + 8.2, "every index against the one index on that column"),
])

H = hv.heap
H.flash(t + 0.1, 2, hold=0.4)
hv.add_heap((4, 751, 0, "(0,4)", 2, "mark grayson", 200, "live"), t=t + 0.5)
H.tint_row(t + 0.5, 4, RED, 0.01, cols=["xmin", "owner"])
H.set(t + 1.1, 2, "xmax", 751, RED, settle=1.4)
hv.set_state(t + 1.3, 2, "old")
H.tint_row(t + 1.5, 2, MUTED, 0.4, cols=["lp", "xmin", "id", "owner", "balance"])
H.tint_row(t + 2.4, 4, WHITE, 0.5, cols=["xmin", "owner"])

tb = t + 2.0
k4, o4 = ("id", 2, 4), ("owner", "mark grayson", 4)
hv.pkey.add(k4, [2, "(0,4)"], t=tb + 0.2, slot=2, flash=False)
hv.pkey.mark(tb + 0.2, k4)
tp.set(tb + 0.4, 0, 1)
hv.oidx.add(o4, ["mark grayson", "(0,4)"], t=tb + 0.9, slot=2, flash=False)
hv.oidx.mark(tb + 0.9, o4)
tp.set(tb + 1.1, 0, 2)

P, S = iv.primary, iv.sec
t2 = t + 4.2
P.flash(t2 + 0.1, 2, hold=1.0)
P.set(t2 + 0.4, 2, "owner", "mark grayson", RED, settle=1.5)
P.set(t2 + 0.55, 2, "trx_id", 751, RED, settle=1.35)

t3 = t + 6.0
iv.delete_mark(t3 + 0.2, S, ("invincible", 2))
iv.add_sec(("mark grayson", 2), t=t3 + 0.9, flash=False)
S.mark(t3 + 0.9, ("mark grayson", 2))
ti.set(t3 + 1.1, 0, 1)

t4 = t + 8.2
for tab in (hv.pkey, hv.oidx, S):
    tab.panel.kids[1].tint(t4 + 0.2, RED, 0.3)
clip.finish(hold=2.0)
