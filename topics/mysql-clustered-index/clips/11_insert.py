"""11 · INSERT: the key decides the place. id 5, then id 4 lands between 3 and
5. One row in the clustered index and one entry in idx_owner.

Article: "Insert".
"""
from cindex import *

clip = Clip("11_insert", "INSERT", number=11)
iv = inno(clip, undo=False, size=0.37, row_h=0.57, pad=0.24, capacity=5, sec_capacity=5, gap=0.9, y=2.1,
              cols=["id", "trx_id", "roll_ptr", "owner", "balance"])
iv.show(0.15)
q1 = sql(clip, 0.6, "INSERT INTO accounts VALUES (5, 'cecil', 500);", type_cps=44)
t = q1.t_done + 0.2
iv.add_row((5, 751, "-", "cecil", 500, "live"), t=t + 0.2)
iv.add_sec(("cecil", 5), t=t + 0.9)
q1.fade(t + 1.9, 0.0, 0.25)
q2 = sql(clip, t + 2.15, "INSERT INTO accounts VALUES (4, 'rex splode', 400);", type_cps=44)
u = q2.t_done + 0.2
clip.steps([
    (0.5, "one page of the table, one of the secondary index"),
    (t, "id 5 goes after id 3"),
    (u, "id 4 arrives last, and lands between 3 and 5"),
    (u + 1.9, "idx_owner gets one entry: the owner and the primary key"),
    (u + 3.8, "there is no separate primary key index to update"),
])
# where does it belong?
P = iv.primary
P.flash(u + 0.1, 3, WHITE, 0.05, hold=0.7); P.flash(u + 0.1, 5, WHITE, 0.05, hold=0.7)
iv.add_row((4, 752, "-", "rex splode", 400, "live"), t=u + 0.7)
iv.add_sec(("rex splode", 4), t=u + 2.0)
v = u + 3.8
P.flash(v, 4, GREEN, 0.08, hold=None); iv.sec.flash(v, ("rex splode", 4), GREEN, 0.08, hold=None)
clip.text("InnoDB", -6.9, -2.15, 0.29, WHITE, weight="bold").rise(v + 0.1)
clip.text("PostgreSQL", -6.9, -2.85, 0.29, MUTED, weight="bold").rise(v + 0.8)
for y, t0, items, fill in ((-2.15, v + 0.2, ("1 row in PRIMARY", "1 entry in idx_owner"), GREEN),
                           (-2.85, v + 0.9, ("1 heap write", "1 entry in the primary key index", "1 entry in the owner index"), MUTED)):
    x = -4.7
    for j, s in enumerate(items):
        p = clip.pill(s, x, y, 0.27, fill, BG, align="left"); p.pop(t0 + 0.12 * j)
        x += p.w + 0.2
clip.finish(hold=2.2)
