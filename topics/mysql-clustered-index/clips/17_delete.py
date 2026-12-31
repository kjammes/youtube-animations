"""17 · DELETE sets a delete mark on the row and on its idx_owner entry.
Nothing is removed, and an older read view can still read the row.

Article: "Delete".
"""
from cindex import *

clip = Clip("17_delete", "DELETE", number=17)
iv = inno(clip, capacity=3, sec_capacity=3)
iv.show(0.15)
q = sql(clip, 0.8, "DELETE FROM accounts WHERE id = 3;")
t = q.t_done + 0.25
P, U, S = iv.primary, iv.undo, iv.sec
clip.steps([
    (t, "first, an undo record that can bring the row back"),
    (t + 2.0, "set the delete mark: one bit in the record's header"),
    (t + 4.0, "delete-mark its entry in every secondary index too"),
    (t + 6.0, "an older read view can still read the row"),
    (t + 8.2, "a delete removes nothing: that is purge's job"),
])
P.mark(t + 0.2, 3)
iv.add_undo(("U1", "id 3", "not deleted", 750, "-"), t=t + 0.6)
c = t + 2.0
P.unmark(c, 3)
P.flash(c + 0.45, 3, AMBER, 0.09, hold=0.9)
for i in (0, 3, 4):
    P.rows[3]["cells"][i].tint(c + 0.4, MUTED, 0.4)
P.set(c + 0.2, 3, "state", "deleted", AMBER)
P.set(c + 0.6, 3, "trx_id", 751, MUTED)
P.set(c + 0.9, 3, "roll_ptr", "U1", BLUE)
k = ("omni-man", 3)
S.flash(t + 4.1, k, AMBER, 0.09, hold=0.9)
iv.delete_mark(t + 4.2, S, k)
r = t + 6.0
iv.roll(r + 0.2, 3, "U1", bulge=0.8)
U.flash(r + 0.8, "U1", GREEN, 0.08, hold=1.1); clip.sfx(r + 0.8, "tick")
e = t + 8.2
for j, s in enumerate(("the row stays", "the entry stays", "the space is not freed")):
    clip.pill(s, S.x0 + 0.02, S.y0 - S.H - 0.65 - 0.55 * j, 0.27, AMBER, BG, align="left").pop(e + 0.2 + 0.2 * j)
clip.finish(hold=2.0)
