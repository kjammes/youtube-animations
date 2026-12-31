"""08 · The same two updates at REPEATABLE READ: PostgreSQL stops B with a
serialization error, InnoDB lets it work on the newest row.

Article: "Two updates of one row" (the second widget case and the text after it).
"""
from lockview import *

clip = Clip("08_two_updates_repeatable_read", "the same at REPEATABLE READ", number=8)
A = Strip(clip, "A", 3.3).show(0.15)
B = Strip(clip, "B", 2.7).show(0.25)
engines(clip, 0.3, y=2.05, size=0.36, sub_left="REPEATABLE READ", sub_right="REPEATABLE READ")
HC, IC = ["lp", "xmin", "xmax", "id", "balance"], ["id", "trx_id", "roll_ptr", "balance"]
S = 0.38
hv = HeapView(clip, rows=[START_ROWS[1]], pkey=False, owner_idx=False, capacity=2, left=L_X0, y=1.2, cols=HC, size=S,
              row_h=0.52, pad=0.3, heap_note="versions of id 2")
iv = InnoView(clip, rows=[INNO_ROWS[1]], sec=False, undo=False, left=R_X0, y=1.2, capacity=1, cols=IC, size=S,
              row_h=0.52, pad=0.3, primary_note="the row, in place")
hv.show(0.4)
iv.show(0.5)
H, P = hv.heap, iv.primary

sa = A.run(0.7, UPD_A)
t = sa.t_done + 0.1
sb = B.run(t + 0.7, UPD_B)
r = sb.t_done + 0.1
tC = r + 2.0
tP, tI = tC + 1.1, tC + 3.6
clip.steps([
    (0.6, "the same two updates, both engines at REPEATABLE READ"),
    (r - 0.3, "B waits. Its snapshot is from before A's commit"),
    (tC - 0.1, "A commits, and B wakes up"),
    (tP, "PostgreSQL: B can't overwrite a version it can't see"),
    (tI, "InnoDB: an UPDATE skips the snapshot and takes the newest row"),
    (tI + 1.9, "PostgreSQL code needs a retry, InnoDB code sees a wait"),
])

# A
hv.add_heap((5, 751, 0, "(0,5)", 2, "invincible", 150, "live"), t=t + 0.15, flash=False)
changed(t + 0.15, H, 5, hold=0.5)
H.set(t + 0.3, 2, "xmax", 751, HELD)
P.set(t + 0.3, 2, "trx_id", 751, WHITE)
P.set(t + 0.3, 2, "roll_ptr", "U1", BLUE)
P.set(t + 0.3, 2, "balance", 150, WHITE)
changed(t + 0.3, P, 2, hold=0.5)

# B waits, with a snapshot from before the commit
sb.wait(r, tC + 0.25)


def snapshot(x, t):
    g = clip.box(5.2, 0.62, PANEL, BLUE, 0.028, x=x + 2.6, y=-1.1, radius=0.1)
    clip.text("B's snapshot", -2.4, 0, 0.24, BLUE, weight="bold", z=0.1, parent=g)
    clip.text("751 not committed", 2.4, 0, 0.24, WHITE, "right", z=0.1, parent=g)
    g.pop(t, from_scale=0.85, sfx="mark")
    return g


s1 = snapshot(L_X0, r + 0.5)
ra = LockTag(clip, "A", "X, record lock", R_X0, -1.1, size=0.24, align="left").pop(t + 0.6, sfx=None)
rb = LockTag(clip, "B", "X, record lock", ra.g.x + ra.w / 2 + 0.2, -1.1, WAIT, size=0.24, align="left")
rb.pop(r + 0.1, wait_until=tC + 0.1)

# A commits
A.run(tC - 0.2, "COMMIT")
H.rows[2]["cells"][H.col_index("xmax")].tint(tC + 0.15, MUTED, 0.3)
old_version(tC + 0.5, H, 2, keep=())
sb.result(tC + 0.3, "awake", WHITE)

ra.release(tC + 0.15)
rb.grant(tC + 0.45)
rb.g.move(tC + 0.7, x=R_X0 + rb.w / 2, dur=0.4, ease="inout")

# PostgreSQL: the error
H.flash(tP + 0.1, 5, RED, 0.09, hold=None)
clip.sfx(tP + 0.1, "mark")
rg = ring(clip, H, 5, "xmin", RED)
rg.pop(tP + 0.4, sfx=None)
s1.kids[1].tint(tP + 0.4, RED, 0.2)
EY = -2.0
e1 = clip.text("ERROR: could not serialize access", L_X0 + 0.02, EY, 0.3, RED, weight="bold")
e2 = clip.text("due to concurrent update", L_X0 + 0.02, EY - 0.42, 0.3, RED, weight="bold")
e1.rise(tP + 0.9, sfx="error")
e2.rise(tP + 1.0)
p1 = clip.pill("balance 150, B has to retry", L_X0, -3.05, 0.26, RED, BG, align="left")
p1.pop(tP + 1.6)

# InnoDB: the newest row
P.flash(tI + 0.2, 2, GREEN, 0.08, hold=1.2)
P.set(tI + 0.6, 2, "trx_id", 752, WHITE)
P.set(tI + 0.6, 2, "roll_ptr", "U2", BLUE)
P.set(tI + 0.6, 2, "balance", 180, WHITE)
n = clip.text("150 + 30, no error", R_X0 + 0.02, EY, 0.3, GREEN, weight="bold")
n.rise(tI + 0.9, sfx="note")
p2 = clip.pill("balance 180", R_X0, -3.05, 0.26, GREEN, BG, align="left")
p2.pop(tI + 1.3, sfx="confirm")

clip.finish(hold=2.0)
