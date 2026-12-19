"""02 · A table is a file of 8 kB pages, numbered from 0. Rows live inside
pages, and a new row goes on any page with room.

Article: "Pages, line pointers and tuples" (first paragraph).
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("02_table_to_pages", "a table is a file of pages", number=2)

N, W, H, GAP = 6, 1.9, 2.5, 0.38
y = 0.35
x_tight = [-(N * W) / 2 + W / 2 + i * W for i in range(N)]
x_spread = [-(N * W + (N - 1) * GAP) / 2 + W / 2 + i * (W + GAP) for i in range(N)]
title = clip.text("accounts", x_tight[0] - W / 2, y + H / 2 + 0.45, 0.34, WHITE, weight="bold")
sub = clip.text("one file on disk", x_tight[0] - W / 2 + 9 * clip.ADV * 0.34 + 0.1, y + H / 2 + 0.45, 0.24, MUTED)
title.rise(0.3); sub.rise(0.4)
whole = clip.outline(N * W + 0.08, H + 0.08, MUTED, 0.03, x=0, y=y, z=Z_FX, radius=0.1)
whole.fade(0.35, 1.0, 0.4)

pages = []
for i in range(N):
    p = clip.mini_page(x_tight[i], y, W, H, label=None, ticks=5, seed=i + 3)
    p.show(0.45 + 0.05 * i, 0.4)
    pages.append(p)

clip.steps([
    (0.5, "a table is one file"),
    (1.9, "split into 8 kB pages, also called blocks"),
    (3.6, "numbered from 0"),
    (5.1, "rows (tuples) live inside the pages"),
    (6.7, "a new row goes on any page with room"),
])

# split
t = 1.9
whole.fade(t, 0.0, 0.3)
clip.sfx(t + 0.1, "whoosh")
for i, p in enumerate(pages):
    p.move(t + 0.1, x=x_spread[i], dur=0.6, ease="inout")
    kb = clip.text("8 kB", x_spread[i], y - H / 2 - 0.35, 0.22, MUTED, "center", "medium")
    kb.rise(t + 0.6 + 0.06 * i)
dots = clip.text("…", x_spread[-1] + W / 2 + 0.35, y, 0.4, MUTED, "center")
dots.show(t + 0.8)

# numbers
t = 3.6
for i in range(N):
    n = clip.text("page %d" % i, x_spread[i], y + H / 2 + 0.28, 0.24, WHITE if i else RED, "center", "bold")
    n.pop(t + 0.1 + 0.1 * i)
title.fade(t, 0.0, 0.3); sub.fade(t, 0.0, 0.3)

# tuples
t = 5.1
for i, p in enumerate(pages):
    for j, tk in enumerate(p.ticks):
        tk.tint(t + 0.05 * (i + j), WHITE, 0.2).tint(t + 0.6 + 0.05 * (i + j), MUTED, 0.4)

# new row
t = 6.7
tgt = pages[3]
new = clip.rect(1.1, 0.09, RED, x=x_spread[3] - W / 2 + 0.15, y=y + 2.6, z=Z_FX, anchor="left")
new.fade(t + 0.1, 1.0, 0.2)
new.move(t + 0.1, y=y - H / 2 + 0.3, dur=0.7, ease="out5")
clip.sfx(t + 0.5, "row")
tgt.hl.fade(t + 0.6, 0.08, 0.2)
tgt.hl.fade(t + 1.3, 0.0, 0.5)
clip.note(t + 0.8, "not in id order: wherever there is room", x_spread[3] - W / 2, y - H / 2 - 0.85, 0.21, RED)

clip.finish(hold=2.0)
