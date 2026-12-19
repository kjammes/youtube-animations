"""12 · Sequential scan vs index scan. An index scan still visits the heap
for every match (xmin/xmax live there), in random page order.

Article: "Search" (strategies 1 and 2).
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("12_seq_vs_index_scan", "sequential scan vs index scan", number=12)

PW, PH, PG = 1.05, 1.2, 0.18
def px(i):
    return -2.2 + PW / 2 + i * (PW + PG)
TOP, BOT = 1.55, -2.35

# --- sequential scan -------------------------------------------------------
h1 = clip.text("Sequential scan", -7.3, 2.75, 0.32, WHITE, weight="bold")
s1 = clip.text("reads every page, in file order", -7.3, 2.3, 0.2, MUTED)
h1.rise(0.2); s1.rise(0.3)
top = [clip.mini_page(px(i), TOP, PW, PH, label="%d" % i, seed=10 + i) for i in range(8)]
for i, p in enumerate(top):
    p.show(0.3 + 0.04 * i)
scan = clip.outline(PW + 0.16, PH + 0.16, RED, 0.04, x=px(0), y=TOP, z=Z_FX, radius=0.1)
t = 1.3
scan.fade(t, 1.0, 0.15)
for i, p in enumerate(top):
    ti = t + 0.3 * i
    if i:
        scan.move(ti, x=px(i), dur=0.22, ease="inout")
    clip.sfx(ti + 0.1, "tick")
    for tk in p.ticks:
        tk.tint(ti + 0.1, WHITE, 0.15)
    p.frame.tint(ti + 0.1, WHITE, 0.15)
scan.fade(t + 0.3 * 8, 0.0, 0.3)
c1 = clip.note(t + 2.5, "8 pages read, in order", -7.3, 1.55, 0.22, WHITE)
clip.note(t + 2.7, "best when you need much of the table", -7.3, 1.15, 0.19, MUTED)

div = clip.line((-7.3, 0.4), (7.4, 0.4), LINE, 0.02)
div.draw(0.4, 0.8)

# --- index scan ------------------------------------------------------------
h2 = clip.text("Index scan", -7.3, 0.0, 0.32, WHITE, weight="bold")
s2 = clip.text("index → TID → heap page, one at a time", -7.3, -0.4, 0.2, MUTED)
h2.rise(3.9); s2.rise(4.0)
bot = [clip.mini_page(px(i), BOT, PW, PH, label="page %d" % i, seed=20 + i, label_size=0.16) for i in range(8)]
for i, p in enumerate(bot):
    p.show(4.0 + 0.04 * i)
idx = Table(clip, -7.3, -1.25, [("key", 3, "right"), ("TID", 5, "left")], capacity=6, size=0.21, row_h=0.33,
            title="accounts_pkey", note="")
pages = [5, 1, 6, 2, 7, 3]
for k, pg in zip(range(10, 16), pages):
    idx.add(k, [k, "(%d,%d)" % (pg, (k * 3) % 7 + 1)])
idx.show(4.2)

t = 5.4
for j, (k, pg) in enumerate(zip(range(10, 16), pages)):
    tj = t + 0.62 * j
    idx.mark(tj, k, RED)
    x0, y0 = idx.row_right(k, dx=0.05)
    a = clip.arrow((x0, y0), (px(pg), BOT + PH / 2 + 0.38), (1.8, 0.0), (0.0, 1.0), color=RED, width=0.03)
    a.draw(tj + 0.05, 0.35)
    p = bot[pg]
    for tk in p.ticks:
        tk.tint(tj + 0.35, WHITE, 0.15)
    p.frame.tint(tj + 0.35, RED, 0.15)
    badge = clip.disc(0.2, RED, x=px(pg), y=BOT, z=Z_TOP)
    num = clip.text(str(j + 1), px(pg), BOT, 0.22, BG, "center", "heavy", z=Z_TOP + 0.05)
    badge.pop(tj + 0.4, 0.3); num.pop(tj + 0.42, 0.3)
    idx.unmark(tj + 0.5, k, 0.3)
    a.unwind(tj + 0.45, 0.3)
clip.note(t + 3.9, "6 rows = 6 heap fetches, in random page order", px(0) - PW / 2, -0.95, 0.21, RED)

clip.steps([
    (0.3, "sequential scan: read every page and check every tuple"),
    (4.0, "index scan: the B-tree gives a TID…"),
    (5.6, "…then the heap page is read to check that tuple"),
    (9.6, "index entries have no xmin/xmax: every match visits the heap"),
    (11.6, "a range of 1,000 keys can mean 1,000 random page reads"),
])
clip.finish(hold=2.0)
