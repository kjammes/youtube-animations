"""16 · Bloat: VACUUM frees space inside the table but does not shrink the
file (only empty pages at the very end are returned). VACUUM FULL rewrites
a compact copy, but locks the table while it runs.

Article: warning "VACUUM does not shrink the file".
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("16_bloat_vacuum_full", "bloat and VACUUM FULL", number=16)

COLS, ROWS = 12, 4
CW, CH, CG = 0.84, 0.6, 0.12
X0 = -(COLS * (CW + CG) - CG) / 2 + CW / 2
def cxy(i):
    return X0 + (i % COLS) * (CW + CG), 1.55 - (i // COLS) * (CH + CG)

LIVE_F, LIVE_O = "#1f4a3a", GREEN
DEAD_F, DEAD_O = "#4d3a1c", AMBER
FREE_F, FREE_O = PANEL, LINE
live = {2, 9, 14, 17, 23, 27, 31, 36, 40}
trailing = set(range(42, 48))

cells = []
for i in range(COLS * ROWS):
    x, y = cxy(i)
    f = clip.rect(CW, CH, LIVE_F, x=x, y=y, z=Z_PANEL, radius=0.06)
    o = clip.outline(CW, CH, LIVE_O, 0.03, x=x, y=y, z=Z_PANEL + 0.01, radius=0.06)
    ti = 0.4 + 0.018 * i
    f.fade(ti, 1.0, 0.2); o.fade(ti, 1.0, 0.2)
    cells.append((f, o))

title = clip.text("accounts", X0 - CW / 2, 2.45, 0.3, WHITE, weight="bold")
title.rise(0.3)
sub = clip.text("on disk", X0 - CW / 2 + 9 * clip.ADV * 0.3, 2.45, 0.22, MUTED)
sub.rise(0.35)
size = clip.text("10 GB", -X0 + CW / 2, 2.45, 0.42, WHITE, "right", "heavy")
size.rise(0.4)

clip.steps([
    (0.4, "a busy table"),
    (2.0, "updates and deletes leave dead tuples"),
    (3.9, "VACUUM: the space is free to reuse, inside the table"),
    (5.8, "only empty pages at the very end go back to the OS"),
    (7.9, "VACUUM FULL writes a compact copy…"),
    (10.0, "…but locks out reads and writes while it runs"),
])

# dead
t = 2.0
for i, (f, o) in enumerate(cells):
    if i not in live:
        ti = t + 0.012 * i
        f.tint(ti, DEAD_F, 0.3); o.tint(ti, DEAD_O, 0.3)

# VACUUM
t = 3.9
for i, (f, o) in enumerate(cells):
    if i not in live:
        ti = t + 0.012 * i
        f.tint(ti, FREE_F, 0.4); o.tint(ti, FREE_O, 0.4)
still = clip.note(t + 0.8, "still 10 GB: bloat", -X0 + CW / 2, 1.95, 0.2, AMBER, align="right")

# truncate the tail
t = 5.8
for i in sorted(trailing):
    f, o = cells[i]
    ti = t + 0.05 * (i - 42)
    f.hide(ti, 0.3); o.hide(ti, 0.3)
size = size.swap(t + 0.5, "≈ 8.8 GB", WHITE)
still.hide(t + 0.3, 0.2)

# VACUUM FULL
t = 7.9
nf = clip.text("new file", X0 - CW / 2, -1.55, 0.22, WHITE, weight="bold")
nf.rise(t)
clip.sfx(t + 0.3, "whoosh")
for k, i in enumerate(sorted(live)):
    f, o = cells[i]
    tx = X0 + k * (CW + CG)
    ti = t + 0.3 + 0.08 * k
    f.move(ti, x=tx, y=-2.2, dur=0.7, ease="inout")
    o.move(ti, x=tx, y=-2.2, dur=0.7, ease="inout")
for i, (f, o) in enumerate(cells):
    if i not in live and i not in trailing:
        f.fade(t + 1.4, 0.25, 0.5); o.fade(t + 1.4, 0.25, 0.5)
size = size.swap(t + 1.6, "≈ 1.9 GB", GREEN)

t = 10.0
lock = clip.pill("ACCESS EXCLUSIVE lock", X0 - CW / 2, -3.05, 0.21, RED, BG, align="left")
lock.pop(t + 0.1, sfx="error")
clip.note(t + 0.4, "no reads, no writes until it finishes", X0 - CW / 2 + lock.w + 0.3, -3.05, 0.2, MUTED)

clip.finish(hold=2.0)
