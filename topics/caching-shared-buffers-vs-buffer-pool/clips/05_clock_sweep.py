"""05 · The clock sweep evicts: the hand lowers counts as it passes and takes the first frame at 0.

Article: "PostgreSQL: the clock sweep", the figure (7:3, 2:0, 9:1, 4:5, 1:2, 6:0). The hand starts on page 7, so the
first victim is page 2, as in the figure.
"""
from cacheview import *

clip = Clip("05_clock_sweep", "the clock sweep finds a frame", number=5)
ck = Clock(clip, -3.55, -0.15, r=2.2, w=1.35, h=1.1, size=0.34, usize=0.21, hand=1.15)
for i, (n, u) in enumerate([(7, 3), (2, 0), (9, 1), (4, 5), (1, 2), (6, 0)]):
    ck.fill(i, n, u)
ck.show(0.15)

log = Table(clip, 1.7, 1.0, [("page", 4, "right"), ("count", 6, "left"), ("the hand", 15, "left")], capacity=6, size=0.26,
            row_h=0.47, title="what the hand finds")
log.show(0.7)
want_l = tag(clip, 0.7, "wanted", 1.72, 2.3, MUTED, 0.21)

def want(t, n, x):
    p = Page(clip, n, x, 2.3, ck.tw, ck.th, 0.34, z=Z_FX)
    p.pop(t)
    p.flash(t + 0.3, RED, None)
    return p

def look(t, key, page, count, does, color=None, dur=0.3):
    log.add(key, [page, count, does], t=t, colors=[None, None, color or MUTED], flash=False)

def passes(t, key, dur=0.55):
    i = ck.k % 6
    u = ck.u[i]
    ck.tint_box(t, i, BLUE, 0.1)
    ck.lower(t + 0.1)
    look(t + 0.1, key, ck.page[i].n, "%d → %d" % (u, u - 1), "moves on")
    ck.tint_box(t + dur - 0.1, i, LINE, 0.2)

def takes(t, key, p, dx, dy):
    i = ck.k % 6
    ck.tint_box(t, i, RED, 0.1)
    look(t + 0.1, key, ck.page[i].n, "0", "replaced by %d" % p.n, RED)
    ck.evict(t + 0.25, i, dx=dx, dy=dy)
    ck.put(t + 0.65, i, p, 1, dur=0.6)
    p.settle(t + 1.6)
    ck.tint_box(t + 1.35, i, LINE, 0.3)
    ck.advance(t + 1.3, 0.35, "tick")

# round 1: page 8
t1 = 1.7
p8 = want(t1, 8, 3.65)
passes(t1 + 1.4, "a")
ck.step_to(t1 + 2.1, 1)
takes(t1 + 2.5, "b", p8, 0.9, 0.5)

# round 2: page 11
t2 = 6.4
p11 = want(t2, 11, 3.65)
passes(t2 + 0.9, "c")
ck.step_to(t2 + 1.4, 3)
passes(t2 + 1.8, "d")
ck.step_to(t2 + 2.3, 4)
passes(t2 + 2.7, "e")
ck.step_to(t2 + 3.2, 5)
takes(t2 + 3.6, "f", p11, -0.9, 0.5)
want_l.fade(t2 + 4.3, 0.0, 0.3)

clip.steps([
    (0.3, "six frames in a circle, a usage count each, and a hand"),
    (t1, "page 8 needs a frame, and none is free"),
    (t1 + 1.4, "a count above 0 only goes down by one"),
    (t1 + 2.5, "the first frame at 0 is replaced. The new page starts at 1"),
    (t2, "page 11 comes: the hand goes on from where it stopped"),
    (t2 + 1.8, "page 4 was read often: it survives several passes"),
    (t2 + 3.6, "page 6 is at 0, so its frame is taken"),
])
clip.finish(hold=2.0)
