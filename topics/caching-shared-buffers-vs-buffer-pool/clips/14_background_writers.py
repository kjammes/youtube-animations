"""14 · Both engines clean dirty pages in the background, so the page to evict is rarely dirty.

Article: "Dirty pages" (table). The clock is the article's figure with four dirty pages; the InnoDB list and the flush
list 5, 9, 2 are the article's figure.
"""
from cacheview import *

clip = Clip("14_background_writers", "cleaning dirty pages ahead of time", number=14)
engines(clip, 0.15, y=3.35)
LX, RX = -7.3, 0.55
ck = Clock(clip, -3.8, 0.3, r=1.62, w=1.08, h=0.88, size=0.27, usize=0.17, hand=0.85, start=1)
for i, (n, u) in enumerate([(7, 3), (2, 0), (9, 1), (4, 5), (1, 2), (6, 0)]):
    ck.fill(i, n, u, dirty=n in (2, 9, 1, 7))
ck.show(0.2)
ls = Lru(clip, RX, 1.45, w=0.96, h=0.65, gap=0.1, mid=0.38, size=0.28, pad=0.12)
ls.fill([7, 2, 5, 1], [9, 4], dirty=(5, 9, 2))
ls.show(0.3)
fx = lambda i: RX + 0.45 + i * 1.05
FY = -0.75
fl = {n: Page(clip, n, fx(i), FY, 0.9, 0.55, 0.26, dirty=True) for i, n in enumerate((5, 9, 2))}
tag(clip, 0.5, "flush list", RX - 0.02, FY + 0.52, WHITE, 0.19, weight="bold")
tag(clip, 0.55, "oldest change first", RX + 1.42, FY + 0.52, MUTED, 0.18)
for p in fl.values():
    p.show(0.6)
dl = PageRow(clip, LX, -2.85, w=0.47, h=0.46, gap=0.102, size=0.19, title="on disk", hot=())
dr = PageRow(clip, RX, -2.85, w=0.47, h=0.46, gap=0.102, size=0.19, title="on disk", hot=())
dl.show(0.4); dr.show(0.45)
for r, ns in ((dl, (2, 9, 1, 7)), (dr, (5, 9, 2))):
    for n in ns:
        r.tiles[n].flash(1.3, AMBER, None)

def write(t, page, row, dur=0.7):
    """a copy of a cached page goes down to its place on disk; the page stays, now clean."""
    page.flash(t, RED, hold=0.3)
    c = Page(clip, page.n, page.x, page.y, 0.8, 0.5, 0.25, z=Z_FX)
    c.fade(t + 0.1, 1.0, 0.05)
    c.flash(t + 0.1, RED, None)
    x, y = row.pos(page.n)
    c.go(t + 0.2, x, y, dur)
    c.scale(t + 0.2, 0.75, dur)
    c.fade(t + 0.2 + dur, 0.0, 0.15)
    clip.sfx(t + 0.2 + dur * 0.9, "row")
    page.clean(t + 0.2 + dur)
    row.tiles[page.n].settle(t + 0.2 + dur, 0.2)

def worker(t, body, x, y=2.7):
    p = clip.pill(body, x, y, 0.2, WHITE, BG, align="left")
    p.pop(t)
    return p

# PostgreSQL: background writer, just ahead of the hand
t = 2.4
b1 = worker(t + 0.1, "background writer", LX)
write(t + 0.5, ck.page[1], dl)
write(t + 1.2, ck.page[2], dl)

# InnoDB: page cleaners, from the tail
t = 4.9
b2 = worker(t + 0.1, "page cleaner threads", RX)
ls.chips[4].flash(t + 0.4, WHITE, hold=0.25)
clip.sfx(t + 0.4, "tick")
write(t + 1.0, ls.chips[9], dr)
fl[9].evict(t + 1.7, dy=0.0001, dur=0.25, sfx=None)
fl[2].go(t + 2.1, fx(1), FY, 0.3)

# PostgreSQL: checkpointer
t = 7.5
b1.fade(t, 0.0, 0.2)
b3 = worker(t + 0.2, "checkpointer", LX)
write(t + 0.5, ck.page[4], dl)
write(t + 0.9, ck.page[0], dl)

# InnoDB: the flush list, oldest first
t = 9.7
def flush(t, n):
    fl[n].flash(t, RED, None)
    write(t + 0.05, ls.chips[n], dr)
    fl[n].fade(t + 0.8, 0.0, 0.25)
flush(t + 0.3, 5)
fl[2].go(t + 1.4, fx(0), FY, 0.25)
flush(t + 1.7, 2)

t5 = 12.2
tag(clip, t5 + 0.1, "empty: nothing left to write", RX, FY, MUTED, 0.19)
clip.steps([
    (0.4, "dirty pages in both caches, older copies on disk"),
    (2.4, "background writer: cleans buffers the hand is about to reach"),
    (4.9, "page cleaners: write from the tail, so free frames appear"),
    (7.5, "checkpointer: writes all that was dirty when it started"),
    (9.7, "page cleaners: also write the flush list, oldest change first"),
    (t5, "the pages stay cached, now clean: cheap to evict"),
])
clip.finish(end=t5 + 2.0)
