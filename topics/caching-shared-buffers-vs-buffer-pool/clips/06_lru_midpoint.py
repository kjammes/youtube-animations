"""06 · InnoDB's LRU list with a midpoint: new pages enter at the head of the old sublist, pages leave from the tail.

Article: "InnoDB: the LRU list with a midpoint", the figure: young 7 2 5 1, old 9 4.
"""
from cacheview import *

clip = Clip("06_lru_midpoint", "InnoDB: the LRU list with a midpoint", number=6)
W, GAP, MID, Y = 1.5, 0.16, 0.9, 1.0
ls = Lru(clip, -5.35 - 0.0, Y, w=W, h=0.9, gap=GAP, mid=MID, size=0.42, lsize=0.24, ends=False, pad=0.16)
ls.fill([7, 2, 5, 1], [9, 4])

# starts as one plain list, then splits
one = clip.box(6 * W + 5 * GAP + 0.32, ls.H, PANEL, LINE, x=ls.x0 + (6 * W + 5 * GAP) / 2 + MID / 2, y=Y, z=Z_PANEL, radius=0.1)
one.show(0.2)
for i, n in enumerate(ls.order):
    p = ls.chips[n]
    p.obj.location.x += MID / 2 if i < 4 else -MID / 2
    p.show(0.3 + 0.07 * i)
clip.sfx(0.2, "appear")
hd = tag(clip, 0.6, "head: last used", ls.spans[0][0] + 0.04, Y - ls.H / 2 - 0.3, MUTED, 0.21)
tl = tag(clip, 0.7, "tail: evicted first", ls.spans[1][1] - 0.04, Y - ls.H / 2 - 0.3, MUTED, 0.21, "right")

t = 2.2
clip.sfx(t + 0.2, "whoosh")
one.hide(t + 0.2, 0.3)
for g in ls.parts:
    g.show(t + 0.25)
for l in ls.labels:
    l.rise(t + 0.5)
for i, n in enumerate(ls.order):
    ls.chips[n].go(t + 0.2, *ls.slot(i), dur=0.5)
share = tag(clip, t + 0.8, "3/8 of the list by default", ls.spans[1][0] + 0.04, Y + ls.H / 2 + 0.62, MUTED, 0.2)
mid = Group(clip, ls.mid_x, 0, Z_FX, name="midpoint")
clip.rect(0.05, ls.H + 0.75, BLUE, x=0, y=Y - 0.2, z=0, parent=mid)
clip.text("midpoint", 0, Y - ls.H / 2 - 0.8, 0.24, BLUE, "center", "bold", parent=mid, z=0)
mid.show(t + 0.7)
clip.sfx(t + 0.7, "note")

disk = PageRow(clip, -4.6, -2.6, w=0.68, h=0.55, gap=0.1, size=0.24, title="on disk", hot=())
disk.show(0.8)

def load(t, n, old, slow=1.0):
    """evict the tail, shift, and let page n in at the midpoint."""
    p = disk.copy(t, n, ls.w, ls.h, 0.42)
    p.move(t + 0.1, y=-0.95, dur=0.35 * slow, ease="out")
    p.move(t + 0.1, x=ls.slot(4)[0], dur=0.45 * slow, ease="inout")
    t2 = t + 0.55 * slow
    ls.evict(t2, old[1], dx=1.0)
    ls.arrange(t2 + 0.25 * slow, [7, 2, 5, 1], [n, old[0]], dur=0.3 * slow, skip=(n,))
    ls.insert(t2 + 0.5 * slow, p, 4, dur=0.35 * slow)
    p.settle(t2 + 1.0 * slow, 0.25)
    return p

t = 4.6
p8 = load(t + 0.2, 8, [9, 4], 1.7)
note = tag(clip, t + 1.0, "not here", ls.slot(0)[0], Y - ls.H / 2 - 0.75, RED, 0.21, "center", sfx="note")
note.fade(t + 2.6, 0.0, 0.3)
t = 8.1
load(t, 11, [8, 9], 1.0)
load(t + 1.45, 12, [11, 8], 1.0)
tag(clip, t + 2.9, "still in place", (ls.slot(0)[0] + ls.slot(3)[0]) / 2, Y - ls.H / 2 - 0.75, GREEN, 0.21, "center", sfx="note")

clip.steps([
    (0.4, "one list of pages, ordered by recency"),
    (2.2, "it is split in two: a young and an old sublist"),
    (4.6, "a page read from disk enters at the midpoint, not at the head"),
    (6.2, "and the page at the tail is evicted"),
    (8.1, "new pages come in: page 8 is never read again"),
    (10.4, "it has passed through and left. The young pages never moved"),
])
clip.finish(hold=2.0)
