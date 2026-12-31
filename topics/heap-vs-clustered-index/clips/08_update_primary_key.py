"""08 · Update the primary key: one index among many against the row's position.

Article: "Update" (third table row, "The primary key is cheap to change in
PostgreSQL and expensive in InnoDB").
"""
from animkit import *
from sideview import *

clip = Clip("08_update_primary_key", "UPDATE · the primary key", number=8)
engines(clip, 0.2, y=2.5)
C = dict(size=0.24, row_h=0.36, pad=0.2)
hv, iv = views(clip, y=1.85, pg=dict(cols=["lp", "xmin", "xmax", "id", "owner", "balance", "state"], **C),
               inno=dict(undo=False, cols=["id", "trx_id", "owner", "balance", "state"], **C))
sql = clip.sql(0.4, "UPDATE accounts SET id = 5 WHERE id = 2;", prompt="sql>")
t = sql.t_done + 0.2

clip.steps([
    (0.7, "now the primary key itself changes"),
    (t, "PostgreSQL: a new tuple, and an entry in every index"),
    (t + 2.3, "that is the same work as for any other indexed column"),
    (t + 4.2, "InnoDB keeps rows in id order, so the row moves to after 3"),
    (t + 6.8, "every secondary index entry holds the key, so each is replaced"),
])

H = hv.heap
H.flash(t + 0.1, 2, hold=0.4)
hv.add_heap((4, 751, 0, "(0,4)", 5, "invincible", 200, "live"), t=t + 0.4)
H.tint_row(t + 0.4, 4, RED, 0.01, cols=["xmin", "id"])
H.set(t + 0.9, 2, "xmax", 751, RED, settle=1.4)
hv.set_state(t + 1.05, 2, "old")
H.tint_row(t + 1.2, 2, MUTED, 0.4, cols=["lp", "xmin", "id", "owner", "balance"])
k4, o4 = ("id", 5, 4), ("owner", "invincible", 4)
hv.pkey.add(k4, [5, "(0,4)"], t=t + 1.4, flash=False)
hv.pkey.mark(t + 1.4, k4)
hv.oidx.add(o4, ["invincible", "(0,4)"], t=t + 1.7, slot=2, flash=False)
hv.oidx.mark(t + 1.7, o4)
H.tint_row(t + 2.6, 4, WHITE, 0.5, cols=["xmin", "id"])
p1 = clip.pill("nothing special", H.x0, TALLY_Y, 0.22, GREEN, BG, align="left")
p1.pop(t + 2.8, sfx="confirm")
clip.note(t + 3.1, "accounts_pkey is one index among many", H.x0 + p1.w + 0.25, TALLY_Y, 0.2, WHITE)

P, S = iv.primary, iv.sec
u = t + 4.2
P.flash(u + 0.2, 2, hold=0.6)
iv.delete_mark(u + 0.5, P, 2)
P.set(u + 0.6, 2, "trx_id", 751, RED, settle=1.2)
iv.add_row((5, 751, "-", "invincible", 200, "live"), t=u + 1.3, flash=False)
P.mark(u + 1.3, 5)
mv = clip.arrow(P.row_right(2, dx=0.06), P.row_right(5, dx=0.06), (0.6, 0), (0.6, 0), color=RED)
mv.draw(u + 1.1, 0.5)
w = t + 6.8
iv.delete_mark(w + 0.2, S, ("invincible", 2))
iv.add_sec(("invincible", 5), t=w + 0.8, flash=False)
S.mark(w + 0.8, ("invincible", 5))
p2 = clip.pill("the row moved", P.x0, TALLY_Y, 0.22, RED, BG, align="left")
p2.pop(u + 1.8, sfx="error")
clip.note(w + 1.4, "and every secondary index changed", P.x0 + p2.w + 0.25, TALLY_Y, 0.2, WHITE)
clip.finish(hold=2.2)
