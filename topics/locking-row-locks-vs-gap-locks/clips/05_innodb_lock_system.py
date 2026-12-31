"""05 · InnoDB keeps the row lock outside the row: an entry in the lock system
that names a page, its records and a mode, granted or waiting.

Article: "InnoDB: the lock is on an index record" (lock system, bitmap) and the
figure in "PostgreSQL: the lock is in the row".
"""
from lockview import *

clip = Clip("05_innodb_lock_system", "InnoDB: the lock is an entry", number=5)
A = Strip(clip, "A", 3.3).show(0.15)
B = Strip(clip, "B", 2.7).show(0.25)

IC = ["id", "trx_id", "roll_ptr", "owner", "balance"]
iv = InnoView(clip, rows=INNO4, sec=False, undo=False, left=-7.4, y=1.4, size=inno_size(clip, IC, 6.7), row_h=0.72, pad=0.14, capacity=4,
              cols=IC, primary_note="leaf page")
iv.show(0.35)
P = iv.primary
LC = [("trx", 3, "left"), ("index", 7, "left"), ("1 2 3 6", 7, "left"), ("mode", 13, "left"), ("status", 7, "left")]
L = LockList(clip, 0.5, 1.4, LC, capacity=4, title="lock system", size=fit(clip, LC, 6.9), row_h=0.72)
L.show(0.45)

sa = A.run(0.8, UPD_A)
t = sa.t_done + 0.15
tb = t + 4.7
sb = B.run(tb, UPD_B)
r = sb.t_done + 0.1
tC = r + 2.1
clip.steps([
    (t, "the row changes, and it only says who changed it last"),
    (t + 1.6, "the lock is an entry apart: this page, this record, this mode"),
    (t + 3.5, "records are marked in a bitmap: one entry can cover many"),
    (r - 0.3, "B asks for the same record: its request is queued"),
    (tC, "A commits: its entry goes, the first in the queue is granted"),
])

# the row
P.set(t + 0.2, 2, "trx_id", 751, WHITE)
P.set(t + 0.3, 2, "roll_ptr", "U1", BLUE)
P.set(t + 0.4, 2, "balance", 150, WHITE)
changed(t + 0.2, P, 2, hold=1.0)
nl = clip.note(t + 0.9, "nothing in the record says \"locked\"", -7.38, P.y0 - P.H - 0.38, 0.23, MUTED)

# A's entry, and what it names
L.add(t + 1.7, "a", ["751", "PRIMARY", "0 1 0 0", "X,REC_NOT_GAP"])
p1 = P.row_right(2, dx=0.05)
q1 = (L.t.x0 - 0.05, L.t.y0 + L.t.slot_y(0))
ptr = clip.arrow(q1, p1, (-0.35, 0), (0.35, 0), color=BLUE, width=0.035)
ptr.draw(t + 2.1, 0.45)
rg = ring(clip, L.t, "a", "1 2 3 6", WHITE)
rg.pop(t + 3.6, sfx="mark")
clip.note(t + 3.8, "one bit per record, set for record 2", L.t.x0 + 0.02, L.t.y0 - L.t.H - 0.38, 0.23, MUTED)
sa.result(t + 1.9, "holds the lock")

# B queues
rg.fade(r - 0.3, 0.0, 0.3)
L.add(r, "b", ["752", "PRIMARY", "0 1 0 0", "X,REC_NOT_GAP"], "waiting")
sb.wait(r, tC + 0.6)

# commit
A.run(tC - 0.2, "COMMIT")
ptr.unwind(tC + 0.3, 0.25)
L.release(tC + 0.3, "a")
ptr2 = clip.arrow(q1, p1, (-0.35, 0), (0.35, 0), color=BLUE, width=0.035)
ptr2.draw(tC + 1.2, 0.4)
L.grant(tC + 0.95, "b")
sb.result(tC + 1.0, "holds the lock")

clip.finish(hold=1.7)
