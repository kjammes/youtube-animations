"""14 · UPDATE of an indexed column: idx_owner gets a delete-marked entry and a
new one. Indexes that don't contain owner are left alone.

Article: "What happens to the indexes" (second case, and the comparison with
PostgreSQL's write amplification).
"""
from cindex import *

clip = Clip("14_update_indexed", "UPDATE an indexed column", number=14)
iv = inno(clip, capacity=3, sec_capacity=4)
S, P, U = iv.sec, iv.primary, iv.undo
B = small_index(clip, "idx_balance", "balance", S.x0, S.y0 - S.H - 0.85, [("100", 1), ("200", 2), ("300", 3)], 3)
iv.show(0.15); B.show(0.5)
q = sql(clip, 0.8, "UPDATE accounts SET owner = 'mark grayson' WHERE id = 2;", type_cps=40)
t = q.t_done + 0.25
clip.steps([
    (t, "undo record first, then the row changes in place"),
    (t + 2.7, "owner is in idx_owner: delete-mark the old entry"),
    (t + 4.6, "and add a new one, at its place in owner order"),
    (t + 6.5, "idx_balance still says primary key 2: nothing to do"),
])
iv.add_undo(("U1", "id 2", "owner invincible", 750, "-"), t=t + 0.2)
P.mark(t + 0.9, 2)
P.set(t + 1.0, 2, "owner", "mark grayson", RED, settle=2.0)
P.set(t + 1.25, 2, "trx_id", 751, RED, settle=1.8)
P.set(t + 1.5, 2, "roll_ptr", "U1", BLUE)
r = iv.roll(t + 1.7, 2, "U1", bulge=0.8)
P.unmark(t + 2.6, 2)
k = ("invincible", 2)
S.flash(t + 2.8, k, AMBER, 0.09, hold=1.4)
iv.delete_mark(t + 3.0, S, k)
iv.add_sec(("mark grayson", 2), t=t + 4.8)
e = t + 6.5
B.flash(e + 0.1, ("200", 2), GREEN, 0.09, hold=None)
x = P.x0 + 0.02
p = clip.pill("1 index touched", x, U.y0 - U.H - 0.5, 0.24, GREEN, BG, align="left"); p.pop(e + 0.7, sfx="confirm")
clip.note(e + 1.0, "PostgreSQL: a new entry in every index", x + p.w + 0.3, U.y0 - U.H - 0.5, 0.21, MUTED)
clip.finish(hold=2.2)
