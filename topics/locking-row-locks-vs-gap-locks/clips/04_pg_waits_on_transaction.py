"""04 · How a PostgreSQL waiter waits: B finds xmax = 751, then asks the lock
manager for a ShareLock on transaction 751. It wakes when 751 ends.

Article: "PostgreSQL: the lock is in the row" ("How a waiter waits" and the
pg_locks output).
"""
from lockview import *

clip = Clip("04_pg_waits_on_transaction", "PostgreSQL: waiting for a transaction", number=4)
A = Lane(clip, "A", -7.4, slots=3).show(0.15)
B = Lane(clip, "B", 0.2, slots=3).show(0.25)
HC = ["xmin", "xmax", "t_ctid", "id", "owner", "balance"]
hv = HeapView(clip, rows=[START_ROWS[1]], pkey=False, owner_idx=False, capacity=2, left=-7.4, y=0.55, size=heap_size(clip, HC, 7.2),
              row_h=0.6, pad=0.14, cols=HC, heap_note="versions of id 2")
hv.show(0.35)
H = hv.heap
MC = [("session", 7, "left"), ("lock on", 15, "left"), ("mode", 13, "left"), ("granted", 7, "left")]
M = LockList(clip, 0.2, 0.55, MC, capacity=4, title="lock manager", note="shared memory", size=fit(clip, MC, 6.4),
             row_h=0.6)
M.show(0.45)

sa = A.run(0.8, 0, UPD_A)
t = sa.t_done + 0.1
sa.result(t + 0.5, "UPDATE 1")
tb = t + 2.3
sb = B.run(tb, 0, UPD_B)
r = sb.t_done + 0.1
tC = r + 4.4
clip.steps([
    (t, "A puts xmax = 751 on the old tuple"),
    (t + 1.5, "A also holds a lock on its own transaction ID"),
    (r, "B finds the tuple: 751 is still running"),
    (r + 1.5, "B doesn't poll the tuple. It asks for a ShareLock on 751"),
    (r + 3.2, "A holds that lock exclusively, so B sleeps"),
    (tC + 0.1, "A commits: the lock on 751 is gone, and B wakes up"),
])

# A writes
hv.add_heap((5, 751, 0, "(0,5)", 2, "invincible", 150, "live"), t=t + 0.2, flash=False)
changed(t + 0.2, H, 5)
H.set(t + 0.5, 2, "xmax", 751, GREEN)
H.set(t + 0.65, 2, "t_ctid", "(0,5)", WHITE)
M.add(t + 1.6, "a", ["A", "transaction 751", "ExclusiveLock"])

# B looks, then waits
H.flash(r + 0.1, 2, WHITE, 0.06, hold=0.9)
rg = ring(clip, H, 2, "xmax", GREEN)
rg.pop(r + 0.2, sfx="mark")
sb.wait(r + 1.6, tC + 0.3)
M.add(r + 0.6, "b", ["B", "transaction 752", "ExclusiveLock"])
M.add(r + 0.95, "bt", ["B", "tuple (0,2)", "ExclusiveLock"])
M.add(r + 1.7, "w", ["B", "transaction 751", "ShareLock"], "waiting")
br = clip.arrow((0.2 + M.t.W + 0.05, M.t.row_right("w")[1]), (0.2 + M.t.W + 0.05, M.t.row_right("a")[1]), (0.55, 0),
                (0.55, 0), color=AMBER, width=0.035)
br.draw(r + 3.2, 0.5)

# the end of 751
A.run(tC - 0.35, 2, "COMMIT")
A.set_state(tC + 0.1, "committed")
rg.fade(tC + 0.1, 0.0, 0.3)
H.rows[2]["cells"][H.col_index("xmax")].tint(tC + 0.1, MUTED, 0.3)
br.fade(tC + 0.05, 0.0, 0.2)
M.release(tC + 0.1, "a")
M.grant(tC + 0.65, "w")
sb.result(tC + 0.7, "awake: goes on with the row")

clip.finish(hold=2.0)
