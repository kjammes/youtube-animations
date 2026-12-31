"""02 · A plain SELECT does not wait for a writer: PostgreSQL still has the old
tuple in the heap, InnoDB rebuilds the old row from the undo log.

Article: "What a lock is, and who it blocks" (readers are the exception) and
"An update, then a read" (first table, first row).
"""
from lockview import *

clip = Clip("02_readers_dont_wait", "readers don't wait", number=2)
A = Strip(clip, "A", 3.3).show(0.15)
B = Strip(clip, "B", 2.7).show(0.25)
engines(clip, 0.3, y=2.05, size=0.36)

HC, IC = ["lp", "xmin", "xmax", "id", "owner", "balance"], ["id", "trx_id", "roll_ptr", "owner", "balance"]
k = dict(row_h=0.43, pad=0.14, y=1.2)
hv = HeapView(clip, rows=HEAP4, pkey=False, owner_idx=False, capacity=5, left=L_X0,
              cols=HC, size=heap_size(clip, HC, 5.9), heap_note=None, **k)
iv = InnoView(clip, rows=INNO4, sec=False, left=R_X0, capacity=4, undo_capacity=1, vgap=0.62,
              cols=IC, size=inno_size(clip, IC, 6.0), undo_cols=["record", "row", "old value"],
              primary_note="the table", **k)
hv.show(0.4)
iv.show(0.5)
H, P = hv.heap, iv.primary

sa = A.run(0.9, UPD_A)
t = sa.t_done + 0.15
sa.result(t + 0.9, "not committed", MUTED)
tb = t + 2.9
sb = B.run(tb, SEL)
r = sb.t_done + 0.2

clip.steps([
    (t, "A changes the balance from 200 to 150"),
    (t + 1.4, "both keep the old value: old tuple in the heap, undo record"),
    (tb, "B reads the same row, with no lock"),
    (r + 0.1, "PostgreSQL: 751 has not committed, the old tuple is visible"),
    (r + 2.2, "InnoDB: follow the roll pointer, rebuild the old row"),
    (r + 4.4, "both answer 200 at once: readers never wait for writers"),
])

# A's update
hv.add_heap((5, 751, 0, "(0,5)", 2, "invincible", 150, "live"), t=t + 0.2, flash=False)
changed(t + 0.2, H, 5)
H.set(t + 0.6, 2, "xmax", 751, GREEN)
add_undo(iv, ("U1", "id 2", "balance 200", 750, "-"), t + 0.35)
P.set(t + 0.6, 2, "balance", 150, WHITE)
P.set(t + 0.6, 2, "trx_id", 751, WHITE)
P.set(t + 0.8, 2, "roll_ptr", "U1", BLUE)
changed(t + 0.6, P, 2)

# B reads in PostgreSQL
no = clip.note(r + 0.3, "751 not committed: skip", L_X0 + 0.02, H.y0 - H.H - 0.32, 0.22, MUTED)
H.flash(r + 0.2, 5, WHITE, 0.05, hold=0.6)
H.tint_row(r + 0.6, 5, DIM)
H.flash(r + 1.1, 2, BLUE, 0.09, hold=None)
clip.sfx(r + 1.1, "mark")
pl = clip.pill("B reads 200", L_X0, -3.05, 0.3, BLUE, BG, align="left")
pl.pop(r + 1.5, sfx="confirm")

# B reads in InnoDB
P.flash(r + 2.3, 2, WHITE, 0.05, hold=0.6)
ar = iv.roll(r + 2.6, 2, "U1")
iv.undo.flash(r + 3.1, "U1", BLUE, 0.09, hold=None)
clip.sfx(r + 3.1, "mark")
pr = clip.pill("B reads 200", R_X0, -3.05, 0.3, BLUE, BG, align="left")
pr.pop(r + 3.5, sfx="confirm")
sb.result(r + 4.4, "balance = 200, no wait", BLUE)

clip.finish(hold=2.0)
