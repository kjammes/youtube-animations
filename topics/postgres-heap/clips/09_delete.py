"""09 · DELETE: set xmax and stop. Nothing is removed yet.

Article: "Delete".  DELETE FROM accounts WHERE id = 3;  -> xmax = 752
"""
from animkit import *
from heapview import *

clip = Clip("09_delete", "DELETE", number=9)
hv = HeapView(clip)
hv.show(0.15)

sql = clip.sql(0.9, "DELETE FROM accounts WHERE id = 3;")
t = sql.t_done + 0.25
clip.steps([
    (t, "find id 3"),
    (t + 1.5, "set xmax = 752. That is the whole delete."),
    (t + 3.5, "the tuple stays, its index entries stay, no space is freed"),
    (t + 6.0, "older snapshots still see omni-man. VACUUM cleans up later."),
])

k3 = ("id", 3, 3)
hv.pkey.mark(t + 0.1, k3)
hv.pointer(t + 0.3, hv.pkey, k3, 3, color=WHITE)
hv.heap.flash(t + 0.7, 3, hold=0.4)

t2 = t + 1.5
hv.heap.set(t2 + 0.15, 3, "xmax", 752, RED)
hv.set_state(t2 + 0.5, 3, "dead")
hv.heap.tint_row(t2 + 0.8, 3, MUTED, 0.5, cols=["lp", "xmin", "t_ctid", "id", "owner", "balance"])

t3 = t + 3.5
hv.pkey.unmark(t3, k3, dur=0.25)
hv.pkey.mark(t3 + 0.3, k3, AMBER)
ko = ("owner", "omni-man", 3)
hv.oidx.mark(t3 + 0.45, ko, AMBER)
hv.pointer(t3 + 0.5, hv.oidx, ko, 3, color=AMBER)
x = hv.heap.x0 + 0.02
for i, body in enumerate(["tuple stays", "index entries stay", "space not freed"]):
    p = clip.pill(body, x, -0.85, 0.21, PANEL_HI, AMBER, align="left", weight="medium")
    p.pop(t3 + 0.7 + 0.25 * i)
    x += p.w + 0.25

t4 = t + 6.0
hv.heap.tint_row(t4 + 0.2, 3, WHITE, 0.4, cols=["owner"])
hv.heap.flash(t4 + 0.2, 3, AMBER, 0.07, hold=1.0)

clip.finish(hold=2.0)
