"""13 · UPDATE of a column no index contains: undo record first, then the row
changes in place. idx_owner is not touched.

Article: "Update" + "What happens to the indexes" (first case).
"""
from cindex import *

clip = Clip("13_update_in_place", "UPDATE in place", number=13)
iv = inno(clip, capacity=3, sec_capacity=3)
iv.show(0.15)
q = sql(clip, 0.8, "UPDATE accounts SET balance = 250 WHERE id = 2;")
t = q.t_done + 0.25
P, U, S = iv.primary, iv.undo, iv.sec
clip.steps([
    (t, "find the row: one search of the clustered index"),
    (t + 1.5, "first, write its old values to the undo log"),
    (t + 3.4, "then change the row where it is"),
    (t + 5.5, "the roll pointer leads back to the old version"),
    (t + 7.3, "no index contains balance, so no index changes"),
])
P.mark(t + 0.2, 2)
iv.add_undo(("U1", "id 2", "balance 200", 750, "-"), t=t + 1.7)
c = t + 3.4
P.set(c + 0.2, 2, "balance", 250, RED, settle=3.4)
P.set(c + 0.6, 2, "trx_id", 751, RED, settle=3.0)
P.set(c + 1.0, 2, "roll_ptr", "U1", BLUE)
iv.roll(t + 5.6, 2, "U1", bulge=0.8)
P.unmark(t + 6.6, 2)
e = t + 7.3
P.flash(e, 2, GREEN, 0.08, hold=None)
for k in S.order:
    S.flash(e + 0.1, k, GREEN, 0.05, hold=0.7)
cx = S.x0 + S.W / 2
clip.pill("0 index writes", cx, S.y0 - S.H - 0.55, 0.26, GREEN, BG).pop(e + 0.4, sfx="confirm")
clip.note(e + 0.7, "the row kept its place", cx, S.y0 - S.H - 1.1, 0.21, MUTED, align="center")
clip.finish(hold=2.0)
