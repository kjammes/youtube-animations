"""03 · Why write a change twice: appending to a log is one stream, writing pages is scattered.

Article: "Log first, page later" (append-only log, random page writes, one page changed many times
before it is written once, small records).
"""
from animkit import *
from logview import *

clip = Clip("03_why_a_log", "why write it twice", number=3)
log = LogStrip(clip, -7.2, 1.75, 14.4, title="log", numbers=False, axis=False, title_dy=1.05)
log.show(0.2)
clip.text("append-only", -6.75, 2.8, 0.2, MUTED).show(0.35)

PX = [-6.6 + 1.2 * i for i in range(12)]
PY = [-0.75, -2.4]
clip.text("data pages", -7.18, 0.5, 0.24, WHITE, weight="bold").show(0.4)
clip.text("anywhere in the table file", -6.1, 0.5, 0.2, MUTED).show(0.45)
pages = {}
for n in range(24):
    p = clip.mini_page(PX[n % 12], PY[n // 12], 0.95, 0.95, "page %d" % n, 3, seed=n, label_size=0.17)
    p.show(0.45 + 0.02 * n, 0.3)
    pages[n] = p

seq = [7, 18, 7, 3, 7, 18, 21, 7, 3, 7]
t1, t2, t3, t4, t5 = 0.9, 3.2, 5.6, 7.9, 11.2
clip.steps([
    (t1, "each change adds a small record at the end of the log"),
    (t2, "the pages it changes are scattered over the table file"),
    (t3, "page 7 has changed five times, so far only in memory"),
    (t4, "the log is one sequential write, the pages are random ones"),
    (t5, "so the log is written at every commit, and the pages later"),
])
counts, seen = {}, {}
for i, n in enumerate(seq):
    t = 1.3 + 0.42 * i
    seen[n] = seen.get(n, 0) + 1
    log.add(i + 1, "page %d" % n, w=1.36, t=t)
    p = pages[n]
    if n not in counts:
        p.frame.tint(t, RED, 0.2)
        g = clip.pill("×1", p.x + 0.42, p.y - 0.42, 0.2, RED, BG, pad=0.1)
        g.fade(t, 1.0, 0.2)
        counts[n] = g
    else:
        counts[n].kids[1] = counts[n].kids[1].swap(t, "×%d" % seen[n], BG, dur=0.25, dy=0.05)
    p.hl.fade(t, 0.09, 0.1)
    p.hl.fade(t + 0.12, 0.0, 0.25)
pages[7].hl.fade(t3 + 0.2, 0.06, 0.3)
counts[7].scale(t3 + 0.2, 1.35, 0.3, "back").scale(t3 + 1.2, 1.0, 0.3)

# the two kinds of write
log.flush_mark(t4 - 0.3, 1000, word="on disk")
log.pos[1000] = log.pos[log.start]
log.flush(t4 + 0.3, 10, dur=0.7)
a = clip.text("10 records, one sequential write", 7.18, 2.8, 0.22, GREEN, "right", "bold")
a.rise(t4 + 1.0)
pen = clip.disc(0.13, WHITE, x=pages[18].x, y=pages[18].y)
pages[7].hl.fade(t4 + 0.6, 0.0, 0.3)
pen.fade(t4 + 1.15, 1.0, 0.15)
for i, n in enumerate([18, 3, 21, 7]):
    t = t4 + 1.2 + 0.45 * i
    if i:
        pen.move(t - 0.25, x=pages[n].x, y=pages[n].y, dur=0.25, ease="inout")
    clip.sfx(t, "tick")
    pages[n].frame.tint(t, GREEN, 0.2)
    counts[n].kids[0].tint(t, GREEN, 0.2)
pen.fade(t4 + 2.9, 0.0, 0.2)
b = clip.text("4 page writes, one for each changed page", 7.18, 0.5, 0.22, GREEN, "right", "bold")
b.rise(t4 + 2.8)

clip.finish(hold=2.0)
