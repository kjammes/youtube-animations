"""08 · UPDATE of an indexed column: not HOT, so every index gets a new entry.

Article: "What happens to the indexes" (write amplification).
  UPDATE accounts SET owner = 'mark grayson' WHERE id = 2;
"""
from animkit import *
from heapview import *

clip = Clip("08_update_indexed", "UPDATE · an indexed column", number=8)
hv = HeapView(clip)
hv.show(0.15)

sql = clip.sql(0.9, "UPDATE accounts SET owner = 'mark grayson' WHERE id = 2;")
t = sql.t_done + 0.25
clip.steps([
    (t, "find id 2, write a new version at (0,4)"),
    (t + 2.4, "link the old one: xmax = 751, t_ctid = (0,4)"),
    (t + 4.3, "owner is indexed, so no HOT: a new entry in every index"),
    (t + 6.9, "old entries stay until VACUUM: write amplification"),
])

k2 = ("id", 2, 2)
hv.pkey.mark(t + 0.1, k2)
hv.pointer(t + 0.3, hv.pkey, k2, 2, color=WHITE)
hv.add_heap((4, 751, 0, "(0,4)", 2, "mark grayson", 200, "live"), t=t + 1.0)
hv.heap.tint_row(t + 1.0, 4, RED, 0.01, cols=["xmin", "owner"])
hv.heap.tint_row(t + 2.6, 4, WHITE, 0.5, cols=["xmin", "owner"])

t2 = t + 2.4
hv.heap.set(t2 + 0.1, 2, "xmax", 751, RED, settle=1.5)
hv.heap.set(t2 + 0.35, 2, "t_ctid", "(0,4)", RED, settle=1.5)
hv.set_state(t2 + 0.6, 2, "old")
hv.heap.tint_row(t2 + 0.9, 2, MUTED, 0.5, cols=["lp", "xmin", "id", "owner", "balance"])
hv.chain(t2 + 0.7, 2, 4)
hv.pkey.unmark(t2 + 1.2, k2)

t3 = t + 4.3
n2 = ("id", 2, 4)
hv.pkey.add(n2, [2, "(0,4)"], t=t3 + 0.1, slot=2)
hv.pointer(t3 + 0.55, hv.pkey, n2, 4, color=RED)
clip.note(t3 + 0.8, "+1 entry, even though id didn't change", hv.pkey.x0 + 0.02, hv.pkey.y0 - hv.pkey.H - 0.3, 0.19, RED)
nm = ("owner", "mark grayson", 4)
hv.oidx.add(nm, ["mark grayson", "(0,4)"], t=t3 + 1.1, slot=2)
hv.pointer(t3 + 1.55, hv.oidx, nm, 4, color=RED)

t4 = t + 6.9
hv.pkey.tint_row(t4 + 0.1, k2, AMBER)
hv.oidx.tint_row(t4 + 0.25, ("owner", "invincible", 2), AMBER)
amp = clip.pill("1 heap write + 2 index writes", hv.heap.x0 + 0.02, -0.85, 0.22, RED, BG, align="left")
amp.pop(t4 + 0.4)
clip.note(t4 + 0.7, "the HOT case wrote 0 index entries", hv.heap.x0 + amp.w + 0.3, -0.85, 0.2, MUTED)

clip.finish(hold=2.0)
