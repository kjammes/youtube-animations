"""15 · Rollback: record the transaction as aborted against undoing every change.

Article: "Old versions and cleanup" (rollback row; "a large rollback has to
undo each change one by one") and "Insert" (rollback row).
"""
from animkit import *
from sideview import *

clip = Clip("15_rollback", "ROLLBACK", number=15)
engines(clip, 0.2, y=2.5)
C = dict(size=0.25, row_h=0.37, pad=0.2)
hv, iv = views(clip, y=1.85, pg=dict(pkey=False, owner_idx=False, capacity=6, cols=["lp", "xmin", "id", "owner", "balance", "state"], **C),
               inno=dict(sec=False, capacity=3, undo_capacity=3, cols=["id", "trx_id", "roll_ptr", "owner", "balance"],
                         undo_cols=["record", "row", "old value"], **C))
H, P, U = hv.heap, iv.primary, iv.undo
tp = Tally(clip, PGX, [("row to restore", "0×")], digits=2).show(0.7)
ti = Tally(clip, INX, [("row to restore", "0×")], digits=2).show(0.8)
s1 = clip.sql(0.3, "BEGIN; UPDATE accounts SET balance = balance + 50;", prompt="sql>", type_cps=38)
t = s1.t_done + 0.15
card = clip.box(4.6, 0.56, PANEL, LINE, 0.028, x=PGX + 2.3, y=-1.6, radius=0.08)
clip.text("transaction 751", -2.1, 0, 0.22, WHITE, weight="bold", z=0.1, parent=card)
st = clip.text("in progress", 2.1, 0, 0.22, MUTED, "right", "medium", z=0.1, parent=card)
card.show(0.6)

r = t + 2.95
clip.steps([
    (0.6, "transaction 751 updates all three rows"),
    (t, "new tuples in the heap, or old values in the undo log"),
    (r + 0.1, "then it rolls back"),
    (r + 1.4, "PostgreSQL records it as aborted. The old tuples still count."),
    (r + 3.7, "InnoDB undoes the changes one by one, newest first"),
    (r + 6.6, "a large rollback costs as much as the changes it undoes"),
])
NAMES = {1: "atom eve", 2: "invincible", 3: "omni-man"}
for i in (1, 2, 3):
    tt = t + 0.3 + 0.3 * i
    hv.add_heap((3 + i, 751, 0, "", i, NAMES[i], i * 100 + 50, "new"), t=tt)
    H.rows[3 + i]["cells"][-1].tint(tt + 0.01, WHITE, 0.01)
    ut = t + 1.5 + 0.35 * i
    iv.add_undo(("U%d" % i, "id %d" % i, "balance %d" % (i * 100), 750, "-"), t=ut)
    P.set(ut + 0.1, i, "balance", i * 100 + 50, RED, settle=0.8)
    P.set(ut + 0.1, i, "trx_id", 751, WHITE)
    P.set(ut + 0.15, i, "roll_ptr", "U%d" % i, BLUE)

s1.fade(r - 0.1, 0.0, 0.25)
s2 = clip.sql(r + 0.1, "ROLLBACK;", prompt="sql>", type_cps=38)

# PostgreSQL: one mark
a = r + 1.4
st = st.swap(a + 0.2, "aborted", RED)
card.kids[1].tint(a + 0.2, RED, 0.2)
for j, lp in enumerate((4, 5, 6)):
    hv.set_state(a + 0.7 + 0.08 * j, lp, "aborted")
    H.tint_row(a + 0.8, lp, MUTED, 0.4, cols=["lp", "xmin", "id", "owner", "balance"])
for lp in (1, 2, 3):
    H.flash(a + 1.1, lp, GREEN, 0.06, hold=None)
tp.nums[0].tint(a + 1.2, GREEN, 0.2)
m = clip.pill("1 mark, done", PGX + 4.85, -1.6, 0.2, GREEN, BG, align="left")
m.pop(a + 1.3, sfx="confirm")
clip.note(a + 1.7, "aborted tuples wait for VACUUM", PGX + 0.02, -2.35, 0.22, AMBER)

# InnoDB: U3, U2, U1
b = r + 3.7
for n, i in enumerate((3, 2, 1)):
    tt = b + 0.3 + 0.95 * n
    k = "U%d" % i
    U.mark(tt, k, RED, dur=0.15)
    P.flash(tt + 0.2, i, hold=0.25)
    P.set(tt + 0.25, i, "balance", i * 100, RED, settle=0.5)
    P.set(tt + 0.3, i, "trx_id", 750, WHITE)
    P.set(tt + 0.35, i, "roll_ptr", "-", WHITE)
    U.remove(tt + 0.6, k)
    ti.nums[0] = ti.nums[0].swap(tt + 0.3, "%d×" % (n + 1), RED, dur=0.25)
clip.finish(hold=2.0)
