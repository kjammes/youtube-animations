"""15 · UPDATE of the primary key: the row belongs somewhere else now. The old
row is delete-marked, a new one goes in, and every index gets a new entry.

Article: "What happens to the indexes" (third case) and the summary table.
"""
from cindex import *

clip = Clip("15_update_primary_key", "UPDATE the primary key", number=15)
iv = inno(clip, capacity=4, sec_capacity=4, undo_capacity=1)
S, P, U = iv.sec, iv.primary, iv.undo
B = small_index(clip, "idx_balance", "balance", S.x0, S.y0 - S.H - 0.85, [("100", 1), ("200", 2), ("300", 3)], 4, row_h=0.42)
iv.show(0.15); B.show(0.5)
q = sql(clip, 0.8, "UPDATE accounts SET id = 7 WHERE id = 2;")
t = q.t_done + 0.25
clip.steps([
    (t, "the key decides the place, so the row can't stay"),
    (t + 1.6, "delete-mark the row at the old key"),
    (t + 3.3, "insert a new row at the new key"),
    (t + 5.1, "every index stored the old key: replace every entry"),
    (t + 7.4, "the most expensive update there is"),
])
P.mark(t + 0.2, 2)
iv.add_undo(("U1", "id 2", "old row", 750, "-"), t=t + 1.0)
P.unmark(t + 1.5, 2)
P.flash(t + 1.95, 2, AMBER, 0.08, hold=1.2)
P.set(t + 1.75, 2, "trx_id", 751, MUTED)
P.set(t + 1.95, 2, "roll_ptr", "U1", BLUE)
r = P.rows[2]
for i in (0, 3, 4):
    r["cells"][i].tint(t + 1.8, MUTED, 0.4)
P.set(t + 2.2, 2, "state", "deleted", AMBER)
iv.add_row((7, 751, "-", "invincible", 200, "live"), t=t + 3.5)
i = t + 5.1
iv.delete_mark(i + 0.1, S, ("invincible", 2))
iv.add_sec(("invincible", 7), t=i + 0.5)
for c in B.rows[("200", 2)]["cells"][:-1]:
    c.tint(i + 1.1, MUTED, 0.4)
B.set(i + 0.9, ("200", 2), "state", "deleted", AMBER)
B.add(("200", 7), ["200", 7, "live"], t=i + 1.4, slot=2, colors=[None, None, GREEN])
e = t + 7.4
x = P.x0 + 0.02
y = U.y0 - U.H - 0.6
p = clip.pill("2 of 2 indexes changed", x, y, 0.24, RED, BG, align="left"); p.pop(e + 0.2, sfx="error")
clip.note(e + 0.5, "primary keys should never change", x + p.w + 0.3, y, 0.21, WHITE)
clip.finish(hold=2.0)
