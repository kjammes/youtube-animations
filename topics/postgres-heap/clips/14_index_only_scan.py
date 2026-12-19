"""14 · Index-only scan: answer from the index, but only for pages the
visibility map marks all-visible; the rest still need a heap fetch.

Article: "Search" (strategy 4, Heap Fetches).
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("14_index_only_scan", "index-only scan", number=14)

sql = clip.sql(0.5, "SELECT id FROM accounts WHERE id BETWEEN 1 AND 6;", size=0.25)
idx = Table(clip, -7.2, 2.15, [("id", 3, "right"), ("TID", 5, "left")], capacity=6, title="accounts_pkey")
for i in range(1, 7):
    idx.add(i, [i, "(%d,%d)" % ((i - 1) // 2, (i - 1) % 2 + 1)])
idx.show(0.3)

PXS = [0.45, 3.05, 5.65]
VM = [True, False, True]
pages, vms = [], []
vh = clip.text("visibility map", -1.0, 2.15, 0.24, WHITE, weight="bold")
vs = clip.text("1 bit per heap page: all-visible?", -1.0, 1.75, 0.19, MUTED)
vh.rise(0.5); vs.rise(0.55)
for i, x in enumerate(PXS):
    p = clip.mini_page(x, -0.15, 2.1, 1.7, label="page %d" % i, ticks=4, seed=40 + i, label_size=0.2)
    p.show(0.6 + 0.08 * i)
    pages.append(p)
    v = clip.pill("all-visible" if VM[i] else "recently changed", x, 1.15, 0.17, GREEN if VM[i] else AMBER, BG)
    v.pop(1.0 + 0.1 * i)
    vms.append(v)

ex = clip.box(9.7, 1.05, PANEL, LINE, 0.025, x=2.55, y=-2.55, radius=0.1)
clip.text("Index Only Scan using accounts_pkey on accounts", -4.6, 0.22, 0.2, WHITE, "left", "medium", z=0.1, parent=ex)
hf_lbl = clip.text("Heap Fetches:", -4.4, -0.2, 0.2, MUTED, "left", "medium", z=0.1, parent=ex)
ex.show(sql.t_done + 0.2)
hf = clip.text("0", -4.4 + 14 * clip.ADV * 0.2, -0.2, 0.2, WHITE, "left", "bold", z=0.1, parent=ex)
hf.show(sql.t_done + 0.3)

clip.steps([
    (sql.t_done + 0.3, "all the columns we need (id) are in the index"),
    (sql.t_done + 1.6, "all-visible page: answer straight from the index"),
    (sql.t_done + 4.2, "not all-visible: still check the tuple in the heap"),
    (sql.t_done + 8.4, "watch Heap Fetches in EXPLAIN (ANALYZE)"),
])

t = sql.t_done + 1.6
fetches = 0
for i in range(1, 7):
    pg = (i - 1) // 2
    idx.mark(t, i, GREEN if VM[pg] else AMBER)
    a = clip.arrow(idx.row_right(i, dx=0.05), (PXS[pg] - 0.6, 1.15), (1.2, 0), (-0.7, 0), color=MUTED, width=0.025, head=0.12)
    a.draw(t + 0.05, 0.35)
    vms[pg].scale(t + 0.35, 1.12, 0.12).scale(t + 0.5, 1.0, 0.2)
    if VM[pg]:
        tag = clip.pill("from index", idx.x0 + idx.W + 0.15, idx.row_right(i)[1], 0.16, PANEL_HI, GREEN, align="left")
        tag.pop(t + 0.5, 0.3)
    else:
        fetches += 1
        pages[pg].frame.tint(t + 0.55, AMBER, 0.2)
        for tk in pages[pg].ticks:
            tk.tint(t + 0.55, WHITE, 0.2)
        tag = clip.pill("heap fetch", idx.x0 + idx.W + 0.15, idx.row_right(i)[1], 0.16, AMBER, BG, align="left")
        tag.pop(t + 0.6, 0.3)
        hf = hf.swap(t + 0.65, str(fetches), AMBER)
    a.unwind(t + 0.75, 0.3)
    idx.unmark(t + 0.9, i, 0.3)
    t += 1.25 if not VM[pg] else 1.1

clip.finish(hold=2.0)
