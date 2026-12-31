"""09 · One transaction, two answers: at REPEATABLE READ InnoDB gives 150 to a
locking read and 200 to a plain read of the same row.

Article: "An update, then a read" (widget case at REPEATABLE READ and the text
on consistent reads and locking reads).
"""
from lockview import *

clip = Clip("09_two_answers", "InnoDB: one transaction, two answers", number=9)
level(clip, 0.2, "InnoDB, REPEATABLE READ")
A = Lane(clip, "A", -7.4).show(0.15)
B = Lane(clip, "B", 0.2).show(0.25)
IC = ["id", "trx_id", "roll_ptr", "owner", "balance"]
UC = [("record", 6, "left"), ("row", 4, "left"), ("old value", 12, "left")]
iv = InnoView(clip, rows=[INNO_ROWS[1]], sec=False, undo=False, left=-7.4, y=0.05, capacity=1, cols=IC,
              size=inno_size(clip, IC, 7.2), row_h=0.62, pad=0.14, primary_note="the newest row")
P = iv.primary
U = Table(clip, 1.6, 0.05, UC, capacity=1, size=0.38, row_h=0.62, pad=0.34, title="undo log", note="old versions")
iv.show(0.35)
U.show(0.45)

sa = A.run(0.7, 0, UPD_A)
t = sa.t_done + 0.1
s1 = B.run(t + 0.8, 1, SEL, inline=True)
r1 = s1.t_done + 0.1
s2 = B.run(r1 + 1.5, 2, SEL + " FOR UPDATE", inline=True)
r2 = s2.t_done + 0.1
tC = r2 + 1.0
s3 = B.run(tC + 2.0, 4, SEL, inline=True)
r3 = s3.t_done + 0.1
clip.steps([
    (t, "A updates the row and hasn't committed"),
    (r1, "a plain read opens B's read view: 200, from the undo log"),
    (r2, "FOR UPDATE wants the newest row and its lock, so it waits"),
    (tC, "A commits: the locking read returns 150"),
    (r3 - 0.1, "the next plain read still uses the old read view: 200"),
    (r3 + 1.9, "same transaction, same row: documented, not a bug"),
])

P.set(t + 0.2, 2, "trx_id", 751, WHITE)
P.set(t + 0.2, 2, "roll_ptr", "U1", BLUE)
P.set(t + 0.2, 2, "balance", 150, WHITE)
changed(t + 0.2, P, 2, hold=0.4)
row = U.add("U1", ["U1", "id 2", "balance 200"], t=t + 0.3, colors=[BLUE, None, None], flash=False)
sa.result(t + 0.4, "holds the lock")

# plain read 1
a1 = clip.arrow(P.row_right(2, dx=0.05), U.row_left("U1", dx=-0.05), color=BLUE)
a1.draw(r1 + 0.15, 0.45)
U.flash(r1 + 0.5, "U1", BLUE, 0.09, hold=0.8)
s1.result(r1 + 0.6, "200", BLUE)

# locking read
a1.fade(r2, 0.25, 0.3)
s2.wait(r2, tC + 0.35, body="waits")
A.run(tC - 0.2, 3, "COMMIT")
A.set_state(tC + 0.1, "committed")
P.flash(tC + 0.4, 2, GREEN, 0.09, hold=None)
s2.result(tC + 0.5, "150")


def answer(x, w, num, body, color, t):
    g = clip.box(w, 1.15, PANEL, color, 0.03, x=x + w / 2, y=-2.45, radius=0.1)
    clip.text(num, -w / 2 + 0.3, 0, 0.62, color, weight="bold", z=0.1, parent=g)
    clip.text(body[0], -w / 2 + 1.5, 0.2, 0.26, WHITE, weight="bold", z=0.1, parent=g)
    clip.text(body[1], -w / 2 + 1.5, -0.2, 0.22, MUTED, z=0.1, parent=g)
    g.pop(t, from_scale=0.85, sfx="confirm")


answer(-7.4, 7.2, "150", ("locking read", "the newest committed row, now locked by B"), GREEN, tC + 0.9)
# plain read 2
a1.fade(r3 + 0.1, 1.0, 0.25)
clip.sfx(r3 + 0.1, "draw")
U.flash(r3 + 0.3, "U1", BLUE, 0.09, hold=None)
s3.result(r3 + 0.5, "200", BLUE)
answer(0.2, 7.2, "200", ("plain read", "B's read view from its first read"), BLUE, r3 + 0.8)

clip.finish(end=r3 + 3.7)
