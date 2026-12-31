"""05 · Update a column no index contains: a new tuple against a change in place.

Article: "Update" (widget case: update the balance of id 2). PostgreSQL writes
the whole row again, HOT because the page has room. InnoDB copies the old
value to the undo log and overwrites the row. No index writes in either.
"""
from animkit import *
from sideview import *

clip = Clip("05_update_not_indexed", "UPDATE · a column no index contains", number=5)
engines(clip, 0.2, y=2.5)
hv, iv = views(clip, y=1.85, pg=dict(idx_capacity=3, size=0.235, pad=0.15), inno=dict(size=0.235, pad=0.15, capacity=3, sec_capacity=3, undo_capacity=1))
sql = clip.sql(0.4, "UPDATE accounts SET balance = 250 WHERE id = 2;", prompt="sql>")
t = sql.t_done + 0.2

clip.steps([
    (0.7, "balance is not in any index"),
    (t, "PostgreSQL writes the whole row again as a new tuple"),
    (t + 2.2, "same page, so the update is HOT: no index is touched"),
    (t + 4.3, "InnoDB copies the old value to the undo log"),
    (t + 6.0, "then it overwrites the row in place"),
    (t + 8.0, "no index writes. The old version: in the heap vs in the undo log"),
])

# PostgreSQL
H = hv.heap
H.flash(t + 0.1, 2, hold=0.6)
hv.add_heap((4, 751, 0, "(0,4)", 2, "invincible", 250, "live"), t=t + 0.7)
H.tint_row(t + 0.7, 4, RED, 0.01, cols=["xmin", "balance"])
H.set(t + 1.4, 2, "xmax", 751, RED, settle=1.4)
H.set(t + 1.55, 2, "t_ctid", "(0,4)", RED, settle=1.4)
hv.set_state(t + 1.7, 2, "old")
H.tint_row(t + 1.9, 2, MUTED, 0.4, cols=["lp", "xmin", "id", "owner", "balance"])
hv.chain(t + 2.0, 2, 4, bulge=0.55)
H.tint_row(t + 2.6, 4, WHITE, 0.5, cols=["xmin", "balance"])
hot = clip.pill("HOT update", H.x0, H.y0 - H.H - 0.42, 0.22, GREEN, BG, align="left")
hot.pop(t + 2.4, sfx="confirm")
clip.note(t + 2.7, "0 index entries written", H.x0 + hot.w + 0.25, H.y0 - H.H - 0.42, 0.22, WHITE)

# InnoDB
P = iv.primary
t2 = t + 4.3
P.flash(t2 + 0.1, 2, hold=0.5)
iv.add_undo(("U1", "id 2", "balance 200", 750, "-"), t=t2 + 0.6)
t3 = t + 6.0
P.set(t3 + 0.1, 2, "balance", 250, RED, settle=1.5)
P.set(t3 + 0.25, 2, "trx_id", 751, RED, settle=1.35)
P.set(t3 + 0.4, 2, "roll_ptr", "U1", BLUE)
P.flash(t3 + 0.1, 2, hold=1.0)
iv.roll(t3 + 0.8, 2, "U1", bulge=0.55)
ip = clip.pill("in place", iv.sec.x0 + iv.sec.W + 0.35, iv.sec.y0 - 0.25, 0.22, GREEN, BG, align="left")
ip.pop(t3 + 1.2, sfx="confirm")
clip.note(t3 + 1.45, "0 index entries written", iv.sec.x0 + iv.sec.W + 0.35, iv.sec.y0 - 0.72, 0.22, WHITE)

# where the old version is now
t4 = t + 8.0
H.flash(t4 + 0.3, 2, AMBER, 0.09, hold=None)
iv.undo.flash(t4 + 0.6, "U1", AMBER, 0.09, hold=None)
clip.note(t4 + 0.4, "old version: in the heap, a full copy", H.x0, H.y0 - H.H - 0.95, 0.22, AMBER)
clip.note(t4 + 0.7, "undo log: only the old value", iv.sec.x0 + iv.sec.W + 0.35, iv.sec.y0 - 1.15, 0.22, AMBER)

clip.finish(hold=2.0)
