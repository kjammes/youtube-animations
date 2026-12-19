"""07 · UPDATE, the HOT case: a new version on the same page, no index writes.

Article: "Update" + "What happens to the indexes" (HOT update).
  UPDATE accounts SET balance = 250 WHERE id = 2;
  old tuple (0,2): xmax 751, t_ctid (0,4)   new tuple (0,4): xmin 751
"""
from animkit import *
from heapview import *

clip = Clip("07_update_hot", "UPDATE · the HOT case", number=7)
hv = HeapView(clip)
hv.show(0.15)

sql = clip.sql(0.9, "UPDATE accounts SET balance = 250 WHERE id = 2;")
t = sql.t_done + 0.25

steps = clip.steps([
    (t, "find id 2 through the primary key"),
    (t + 1.5, "write a complete new tuple, xmin = 751"),
    (t + 3.1, "mark the old one: xmax = 751, t_ctid = (0,4)"),
    (t + 5.0, "balance isn't indexed and page 0 has room: HOT"),
    (t + 7.0, "readers follow t_ctid to the newest version"),
])

# 1. lookup
k2 = ("id", 2, 2)
hv.pkey.mark(t + 0.1, k2)
p = hv.pointer(t + 0.3, hv.pkey, k2, 2, color=WHITE)
hv.heap.flash(t + 0.7, 2, hold=0.5)

# 2. the new tuple
t2 = t + 1.5
hv.add_heap((4, 751, 0, "(0,4)", 2, "invincible", 250, "live"), t=t2 + 0.15)
hv.heap.tint_row(t2 + 0.15, 4, RED, 0.01, cols=["xmin", "balance"])
hv.heap.tint_row(t2 + 1.4, 4, WHITE, 0.5, cols=["xmin", "balance"])

# 3. the old version
t3 = t + 3.1
hv.heap.set(t3 + 0.1, 2, "xmax", 751, RED, settle=1.6)
hv.heap.set(t3 + 0.35, 2, "t_ctid", "(0,4)", RED, settle=1.6)
hv.set_state(t3 + 0.6, 2, "old")
hv.heap.tint_row(t3 + 0.9, 2, MUTED, 0.5, cols=["lp", "xmin", "id", "owner", "balance"])
ch = hv.chain(t3 + 0.7, 2, 4)

# 4. HOT
t4 = t + 5.0
hv.pkey.unmark(t4, k2)
hot = clip.pill("HOT update", hv.heap.x0 + 0.05, -0.85, 0.24, RED, BG, align="left")
hot.pop(t4 + 0.15, sfx="confirm")
clip.note(t4 + 0.4, "heap-only tuple: the chain never leaves the page", hv.heap.x0 + hot.w + 0.3, -0.85, 0.22, MUTED)
hv.slot_note(t4 + 0.6, hv.pkey, "no new entry: still (0,2)")
hv.slot_note(t4 + 0.75, hv.oidx, "no new entry")

# 5. reader walks the chain
t5 = t + 7.0
hv.pkey.flash(t5 + 0.1, k2, hold=1.2)
p.tint(t5 + 0.1, RED, 0.2)
hv.heap.flash(t5 + 0.45, 2, AMBER, 0.16, hold=0.4)
hv.heap.flash(t5 + 0.95, 4, GREEN, 0.07, hold=None)

clip.finish(hold=2.0)
