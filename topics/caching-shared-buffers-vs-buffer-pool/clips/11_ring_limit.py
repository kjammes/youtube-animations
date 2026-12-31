"""11 · The limit of the ring: it is filled with the clock sweep, and the hand lowers the hot pages' counts.

Article: "What a big scan does to each cache", the case "A second big scan in a row" (hot; hot; scan; scan).
Model at page 5 of the second scan: 1:2 2:2 3:2 12:1 11:1 4:1, the hand on frame 0. It goes round once (all counts drop,
the ring's own frame is skipped), a second time over 1 2 3, and stops on page 12. End: 1:0 2:0 3:0.
"""
from cacheview import *

clip = Clip("11_ring_limit", "the ring doesn't protect the counts", number=11)
ck = Clock(clip, -3.55, -0.2, r=2.2, w=1.35, h=1.1, size=0.34, usize=0.21, hand=1.15)
for i, (n, u) in enumerate([(1, 2), (2, 2), (3, 2), (12, 1), (11, 1)]):
    ck.fill(i, n, u, hot=n in HOT)
ck.show(0.15)

tb = Table(clip, 1.35, 1.0, [("hot page", 8, "right"), ("before", 6, "right"), ("1st pass", 8, "right"), ("2nd pass", 8, "right")],
           capacity=3, size=0.26, row_h=0.52, title="usage counts of the hot pages")
for n in HOT:
    tb.add(n, [n, 2, "", ""], colors=[GREEN, None, None, None])
tb.show(0.6)

lab = tag(clip, 0.7, "the scan reads", 1.37, 2.35, MUTED, 0.21)
def want(t, n):
    p = Page(clip, n, 4.2, 2.35, ck.tw, ck.th, 0.34, z=Z_FX)
    p.pop(t)
    p.flash(t + 0.3, RED, None)
    return p

def ring(t, i):
    x, y = ck.pts[i]
    o = clip.outline(ck.w + 0.16, ck.h + 0.16, WHITE, 0.05, x=x, y=y, z=Z_FX - 0.6, radius=0.13)
    o.fade(t, 1.0, 0.2)
    a = 90 - 60 * i
    dx = -0.95 if i == 5 else 0.0
    tag(clip, t + 0.1, "ring", x + (dx if i == 5 else 0.95), y, WHITE, 0.2, "right" if i == 5 else "left", "bold")
    return o

# page 4: the free frame
t1 = 1.7
p4 = want(t1, 4)
ck.put(t1 + 0.9, 5, p4, 1, dur=0.6)
p4.settle(t1 + 1.8)
ring(t1 + 1.4, 5)

# page 5: the sweep
t2 = 3.8
p5 = want(t2, 5)
DT = 0.39
ts = t2 + 0.95
def pass_hot(t, k, i, col):
    ck.lower(t)
    ck.tint_box(t, i, BLUE, 0.08)
    ck.tint_box(t + DT - 0.06, i, LINE, 0.15)
    if col:
        tb.set(t + 0.05, i + 1, col, ck.u[i], RED if ck.u[i] == 0 else WHITE)
k = 0
order = [0, 1, 2, 3, 4, 6, 7, 8]           # 5 is the ring's own frame: passed over
for j, step in enumerate(order):
    tj = ts + DT * j + (0.25 if j >= 5 else 0.0)
    if j:
        ck.step_to(tj - 0.26, step, 0.24 if step != 6 else 0.26)
    i = step % 6
    pass_hot(tj, step, i, None if i > 2 else ("1st pass" if step < 6 else "2nd pass"))
t3 = ts + DT * len(order) + 0.3
ck.step_to(t3 - 0.22, 9, 0.24)
ck.evict(t3 + 0.2, 3, dx=0.0, dy=-0.7)
ck.put(t3 + 0.5, 3, p5, 1, dur=0.6)
p5.settle(t3 + 1.3)
ring(t3 + 1.0, 3)
lab.fade(t3 + 0.6, 0.0, 0.3)
ck.advance(t3 + 1.1, 0.3, "tick")

t4 = t3 + 1.45
tag(clip, t4 + 0.2, "still cached, but at 0", 1.37, -1.5, RED, 0.24, weight="bold", sfx="error")
tag(clip, t4 + 0.4, "0 is exactly what the hand looks for", 1.37, -1.92, MUTED, 0.21)
t5 = t4 + 1.45
ck.hit(t5 + 0.2, 1)
tag(clip, t5 + 0.5, "page 2 is read again: back to 1", 1.37, -2.55, GREEN, 0.21, sfx=None)

clip.steps([
    (0.3, "a second big scan, and nobody read the hot pages in between"),
    (t1, "its ring starts empty. Page 4 takes the last free frame"),
    (t2, "for page 5 the scan needs the clock hand"),
    (ts, "each time the hand passes a page, it takes one point"),
    (t3, "page 12 is replaced. No hot page was evicted"),
    (t4, "but their counts went from 2 to 1 to 0"),
    (t5, "a page that is read between scans stays ahead of the hand"),
])
clip.finish(hold=1.7)
