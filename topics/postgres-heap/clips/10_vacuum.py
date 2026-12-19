"""10 · VACUUM: free dead tuples, keep a redirect for the HOT chain, remove
dead index entries, free line pointers.

Article: "VACUUM: cleaning up old versions". The table after the HOT update
of id 2 and the delete of id 3. Afterwards (heap_page_items):
  lp 1 normal, lp 2 redirect -> 4, lp 3 unused, lp 4 normal
"""
from animkit import *
from heapview import *

clip = Clip("10_vacuum", "VACUUM", number=10)
rows = [
    (1, 750, 0, "(0,1)", 1, "atom eve", 100, "live"),
    (2, 750, 751, "(0,4)", 2, "invincible", 200, "dead"),
    (3, 750, 752, "(0,3)", 3, "omni-man", 300, "dead"),
    (4, 751, 0, "(0,4)", 2, "invincible", 250, "live"),
]
idx = {
    "pkey": [(("id", 1, 1), [1, "(0,1)"]), (("id", 2, 2), [2, "(0,2)"]), (("id", 3, 3), [3, "(0,3)"])],
    "owner": [(("owner", "atom eve", 1), ["atom eve", "(0,1)"]), (("owner", "invincible", 2), ["invincible", "(0,2)"]),
              (("owner", "omni-man", 3), ["omni-man", "(0,3)"])],
}
hv = HeapView(clip, rows=rows, index_rows=idx)
hv.show(0.15)
chain = hv.chain(0.7, 2, 4, color=MUTED, dur=0.4)
fsm, fill = fsm_bar(clip, hv.heap.x0 + 0.02, -1.0, 0.45)
fsm.show(0.6)

sql = clip.sql(1.0, "VACUUM accounts;")
t = sql.t_done + 0.25
clip.steps([
    (t, "scan the heap for versions no snapshot can see"),
    (t + 2.4, "HOT chain: free the old tuple, keep lp 2 as a redirect to lp 4"),
    (t + 4.7, "remove index entries that point at dead tuples"),
    (t + 6.7, "free line pointer 3, record the space in the free space map"),
    (t + 8.7, "space is reused inside the table. The file doesn't shrink."),
])

# 1. scan
H = hv.heap
scan = clip.rect(H.W - 0.08, H.row_h * 0.86, WHITE, x=H.x0 + 0.04, y=H.y0 + H.slot_y(0), z=Z_FX, anchor="left", radius=0.05)
scan.fade(t + 0.1, 0.06, 0.2)
for i, lp in enumerate([1, 2, 3, 4]):
    if i:
        scan.move(t + 0.1 + 0.45 * i, y=H.y0 + H.slot_y(i), dur=0.3, ease="inout")
    clip.sfx(t + 0.1 + 0.45 * i, "tick")
    if lp in (2, 3):
        H.flash(t + 0.3 + 0.45 * i, lp, AMBER, 0.09, hold=1.0)
scan.fade(t + 2.0, 0.0, 0.3)

# 2. HOT chain -> redirect
t2 = t + 2.4
for j, col in enumerate(["xmin", "xmax", "t_ctid", "id", "owner", "balance"]):
    H.rows[2]["cells"][H.col_index(col)].hide(t2 + 0.2 + 0.04 * j, 0.3)
st2 = hv.set_state(t2 + 0.5, 2, "redirect", settle=None)
st2.tint(t2 + 0.9, BLUE, 0.01)
chain.tint(t2 + 0.6, BLUE, 0.4)
clip.note(t2 + 0.9, "the index still says (0,2)", hv.pkey.x0 + 0.02, hv.pkey.y0 - hv.pkey.H - 0.3, 0.19, BLUE)

# 3. dead index entries
t3 = t + 4.7
k3, o3 = ("id", 3, 3), ("owner", "omni-man", 3)
hv.pkey.strike(t3 + 0.1, k3, AMBER)
hv.oidx.strike(t3 + 0.25, o3, AMBER)
hv.pkey.remove(t3 + 0.9, k3)
hv.oidx.remove(t3 + 1.05, o3)

# 4. free lp 3
t4 = t + 6.7
for j, col in enumerate(["xmin", "xmax", "t_ctid", "id", "owner", "balance"]):
    H.rows[3]["cells"][H.col_index(col)].hide(t4 + 0.1 + 0.04 * j, 0.3)
H.rows[3]["cells"][0].tint(t4 + 0.3, DIM)
hv.set_state(t4 + 0.4, 3, "unused")
fill.scale_x(t4 + 0.6, 0.72, 0.6)
fill.tint(t4 + 0.6, WHITE, 0.15).tint(t4 + 0.8, GREEN, 0.4)
legend = clip.text("lp_flags:  0 unused · 1 normal · 2 redirect · 3 dead", H.x0 + 0.02, -2.4, 0.2, MUTED, weight="regular")
legend.rise(t4 + 0.9)

clip.finish(hold=2.2)
