"""13 · Bitmap heap scan: collect every matching TID, sort by page, read
each heap page once in file order.

Article: "Search" (strategy 3).
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("13_bitmap_heap_scan", "bitmap heap scan", number=13)

PW, PH, PG = 1.05, 1.2, 0.18
def px(i):
    return -2.2 + PW / 2 + i * (PW + PG)
BOT = -2.35

tids = [(5, 2), (1, 7), (5, 9), (3, 1), (1, 2), (7, 4), (3, 8)]
idx = Table(clip, -7.3, 2.45, [("key", 3, "right"), ("TID", 5, "left")], capacity=7, size=0.21, row_h=0.34,
            title="index", note="WHERE key BETWEEN 20 AND 26")
for k, (p, l) in zip(range(20, 27), tids):
    idx.add(k, [k, "(%d,%d)" % (p, l)])
idx.show(0.2)
pages = [clip.mini_page(px(i), BOT, PW, PH, label="%d" % i, seed=30 + i) for i in range(8)]
for i, p in enumerate(pages):
    p.show(0.4 + 0.04 * i)
hp = clip.text("heap pages", px(0) - PW / 2, BOT - PH / 2 - 0.35, 0.2, MUTED)
hp.show(0.5)

clip.steps([
    (0.3, "a bitmap heap scan first collects every matching TID"),
    (3.4, "then sorts them by page"),
    (5.4, "and reads each page once, in file order"),
    (8.6, "one read per page, not per row. It can also combine indexes (a = 1 OR b = 2)."),
])

# 1. collect
bl = clip.text("bitmap", -3.9, 1.95, 0.22, WHITE, weight="bold")
bl.rise(0.9)
chips = []
for j, (k, (p, l)) in enumerate(zip(range(20, 27), tids)):
    x0, y0 = idx.row_right(k)
    c = clip.pill("(%d,%d)" % (p, l), x0 - 0.6, y0, 0.19, PANEL_HI, WHITE, z=Z_FX, weight="medium")
    tj = 1.0 + 0.28 * j
    idx.flash(tj, k, RED, 0.08, hold=0.2)
    c.fade(tj, 1.0, 0.15)
    c.move(tj, x=-3.9 + c.w / 2 + j * 1.18, y=1.4, dur=0.55, ease="out")
    chips.append((c, p, l))

# 2. sort by page
t = 3.6
bl.fade(t, 0.0, 0.3)
stack = {}
clip.sfx(t, "whoosh")
for j, (c, p, l) in sorted(enumerate(chips), key=lambda e: (e[1][1], e[1][2])):
    n = stack.get(p, 0)
    stack[p] = n + 1
    c.move(t + 0.08 * j, x=px(p), y=-0.55 - 0.45 * n, dur=0.7, ease="inout")
for p in sorted(stack):
    pages[p].frame.tint(t + 0.6, WHITE, 0.3)

# 3. read pages in order
t = 5.5
scan = clip.outline(PW + 0.16, PH + 0.16, RED, 0.04, x=px(1), y=BOT, z=Z_FX, radius=0.1)
scan.fade(t, 1.0, 0.15)
for i, p in enumerate(sorted(stack)):
    ti = t + 0.7 * i
    if i:
        scan.move(ti, x=px(p), dur=0.35, ease="inout")
    clip.sfx(ti + 0.25, "tick")
    for tk in pages[p].ticks:
        tk.tint(ti + 0.25, WHITE, 0.15)
    for c, cp, _ in chips:
        if cp == p:
            c.kids[0].tint(ti + 0.25, GREEN, 0.2)
            c.kids[1].tint(ti + 0.25, BG, 0.2)
scan.fade(t + 0.7 * 4, 0.0, 0.3)
cnt = clip.pill("7 rows · 4 page reads", px(0) - PW / 2, 0.45, 0.22, RED, BG, align="left")
cnt.pop(t + 3.0)

clip.finish(hold=2.0)
