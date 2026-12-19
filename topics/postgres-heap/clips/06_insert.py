"""06 · INSERT: free space map -> heap tuple -> one entry in every index.

Article: "Insert". A fourth row on the starting table:
  INSERT INTO accounts VALUES (4, 'cecil', 400);
The heap appends it wherever there is room (0,4); each index puts its
entry in key order (cecil sorts between atom eve and invincible).
"""
from animkit import *
from heapview import *

clip = Clip("06_insert", "INSERT", number=6)
hv = HeapView(clip)
hv.show(0.15)

sql = clip.sql(0.9, "INSERT INTO accounts VALUES (4, 'cecil', 400);")
t = sql.t_done + 0.25
clip.steps([
    (t, "find a page with room in the free space map"),
    (t + 1.9, "write the tuple: xmin = this transaction, xmax = 0"),
    (t + 3.8, "add an entry to every index"),
    (t + 6.2, "the heap is unordered. Only the indexes are sorted."),
])

# 1. free space map
fsm, fill = fsm_bar(clip, hv.heap.x0 + 0.02, -1.0, 0.62)
fsm.show(t + 0.1)
fill.tint(t + 0.5, WHITE, 0.15).tint(t + 0.7, GREEN, 0.4)
ax = hv.heap.x0 + 6.6
up = clip.arrow((ax, -1.4), (ax, -0.3), (0, 0.3), (0, -0.3), color=GREEN)
up.draw(t + 0.6, 0.45)
clip.note(t + 0.9, "page 0 has room", ax + 0.25, -0.75, 0.2, GREEN)

# 2. the tuple
t2 = t + 1.9
hv.add_heap((4, 753, 0, "(0,4)", 4, "cecil", 400, "live"), t=t2 + 0.15)
hv.heap.tint_row(t2 + 0.15, 4, RED, 0.01, cols=["xmin", "xmax"])
hv.heap.tint_row(t2 + 2.0, 4, WHITE, 0.5, cols=["xmin", "xmax"])
fill.scale_x(t2 + 0.4, 0.55, 0.5)

# 3. every index
t3 = t + 3.8
k4 = ("id", 4, 4)
hv.pkey.add(k4, [4, "(0,4)"], t=t3 + 0.1)
hv.pointer(t3 + 0.5, hv.pkey, k4, 4, color=RED)
kc = ("owner", "cecil", 4)
hv.oidx.add(kc, ["cecil", "(0,4)"], t=t3 + 0.9, slot=1)
hv.pointer(t3 + 1.35, hv.oidx, kc, 4, color=RED)
cost = clip.pill("1 heap write + 2 index inserts", hv.heap.x0 + 0.02, -2.35, 0.21, PANEL_HI, WHITE, align="left", weight="medium")
cost.pop(t3 + 1.6)
clip.note(t3 + 1.9, "each insert is a B-tree descent", hv.heap.x0 + cost.w + 0.3, -2.35, 0.2, MUTED)

# 4. unordered vs sorted
t4 = t + 6.2
hv.heap.mark(t4 + 0.1, 4, GREEN)
clip.note(t4 + 0.2, "next free slot", hv.heap.x0 + hv.heap.W + 0.15, hv.heap.row_right(4)[1], 0.19, GREEN)
hv.oidx.mark(t4 + 0.5, kc, GREEN)
hv.pkey.mark(t4 + 0.6, k4, GREEN)

clip.finish(hold=2.0)
