"""07 · Two updates of one row at each engine's default level: B waits, then
builds on A's 150. Both end at 180.

Article: "Two updates of one row" (table and the first widget case).
"""
from lockview import *

clip = Clip("07_two_updates_defaults", "two updates of one row", number=7)
A = Strip(clip, "A", 3.3).show(0.15)
B = Strip(clip, "B", 2.7).show(0.25)
engines(clip, 0.3, y=2.05, size=0.36, sub_left="READ COMMITTED, its default", sub_right="REPEATABLE READ, its default")
HC, IC = ["lp", "xmin", "xmax", "id", "balance"], ["id", "trx_id", "roll_ptr", "balance"]
S = 0.38
hv = HeapView(clip, rows=[START_ROWS[1]], pkey=False, owner_idx=False, capacity=3, left=L_X0, y=1.2, cols=HC, size=S,
              row_h=0.52, pad=0.3, heap_note="versions of id 2")
iv = InnoView(clip, rows=[INNO_ROWS[1]], sec=False, left=R_X0, y=1.2, capacity=1, undo_capacity=2, vgap=0.62, cols=IC,
              undo_cols=["record", "old value"], size=S, row_h=0.52, pad=0.3, primary_note="the row, in place")
hv.show(0.4)
iv.show(0.5)
H, P = hv.heap, iv.primary

sa = A.run(0.75, UPD_A)
t = sa.t_done + 0.1
sb = B.run(t + 1.2, UPD_B)
r = sb.t_done + 0.1
tC = r + 1.9
tP, tI = tC + 0.95, tC + 2.9
clip.steps([
    (t, "A takes 50 away: 200 becomes 150"),
    (r - 0.6, "B wants the same row, and has to wait in both"),
    (tC - 0.1, "A commits"),
    (tP, "PostgreSQL: B re-checks the newer version and adds 30 to it"),
    (tI, "InnoDB: an UPDATE works on the newest committed row"),
    (tI + 1.8, "both end at 180: B built on A's 150, no update is lost"),
])

# A
hv.add_heap((5, 751, 0, "(0,5)", 2, "invincible", 150, "live"), t=t + 0.2, flash=False)
changed(t + 0.2, H, 5)
H.set(t + 0.4, 2, "xmax", 751, HELD)
add_undo(iv, ("U1", "id 2", "balance 200", 750, "-"), t + 0.35)
P.set(t + 0.5, 2, "trx_id", 751, WHITE)
P.set(t + 0.5, 2, "roll_ptr", "U1", BLUE)
P.set(t + 0.5, 2, "balance", 150, WHITE)
changed(t + 0.5, P, 2)
TY = -1.7
la = LockTag(clip, "A", "xmax = 751", L_X0, TY, size=0.24, align="left").pop(t + 0.6)
ra = LockTag(clip, "A", "X, record lock", R_X0, -2.75, size=0.24, align="left").pop(t + 0.7, sfx=None)

# B waits
sb.wait(r, tC + 0.25)
lb = LockTag(clip, "B", "waits for transaction 751", la.g.x + la.w / 2 + 0.2, TY, WAIT, size=0.24, align="left")
lb.pop(r + 0.1, wait_until=tC + 0.1)
rb = LockTag(clip, "B", "X, record lock", ra.g.x + ra.w / 2 + 0.2, -2.75, WAIT, size=0.24, align="left")
rb.pop(r + 0.2, wait_until=tC + 0.1, sfx=None)

# A commits
A.run(tC - 0.2, "COMMIT")
la.release(tC + 0.15)
ra.release(tC + 0.15)
H.rows[2]["cells"][H.col_index("xmax")].tint(tC + 0.15, MUTED, 0.3)
old_version(tC + 0.5, H, 2, keep=())
sb.result(tC + 0.3, "awake", WHITE)

# PostgreSQL
lb.release(tC + 0.4)
H.flash(tP + 0.1, 5, WHITE, 0.06, hold=0.8)
lb2 = LockTag(clip, "B", "xmax = 752", L_X0, TY, size=0.24, align="left").pop(tP + 0.5)
H.set(tP + 0.5, 5, "xmax", 752, HELD)
hv.add_heap((6, 752, 0, "(0,6)", 2, "invincible", 180, "live"), t=tP + 0.8, flash=False)
changed(tP + 0.8, H, 6)

# InnoDB
rb.grant(tC + 0.45)
rb.g.move(tC + 0.7, x=R_X0 + rb.w / 2, dur=0.4, ease="inout")
add_undo(iv, ("U2", "id 2", "balance 150", 751, "U1"), tI + 0.3)
P.set(tI + 0.5, 2, "trx_id", 752, WHITE)
P.set(tI + 0.5, 2, "roll_ptr", "U2", BLUE)
P.set(tI + 0.5, 2, "balance", 180, WHITE)
changed(tI + 0.5, P, 2)

# the same end
sb.result(tI + 1.7, "1 row updated")
for x in (L_X1 - 0.1, R_X1 - 0.1):
    p = clip.pill("balance 180", x, -2.75, 0.32, GREEN, BG, align="right")
    p.pop(tI + 1.8, sfx="confirm")

clip.finish(hold=1.9)
