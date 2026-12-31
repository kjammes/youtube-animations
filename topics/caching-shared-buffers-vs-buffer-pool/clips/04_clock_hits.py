"""04 · A hit in textbook LRU moves a page in a shared list. In PostgreSQL's clock sweep it only raises a counter.

Article: "PostgreSQL: the clock sweep". The clock ends in the state of the article's figure:
  page 7 usage 3 · page 2 usage 0 · page 9 usage 1 · page 4 usage 5 · page 1 usage 2 · page 6 usage 0
"""
from cacheview import *

clip = Clip("04_clock_hits", "a hit: LRU moves a page, the clock sweep counts", number=4)
engines(clip, 0.15, y=3.2, left="textbook LRU", right="PostgreSQL's clock sweep", sub_left="", sub_right="")

# --- left: one list, ordered by last use ------------------------------------
W, H, STEP, TOP, LX = 1.7, 0.6, 0.76, 1.95, -2.6
order = [9, 1, 2, 7, 4, 6]
ly = lambda i: TOP - i * STEP
chips = {n: Page(clip, n, LX, ly(i), W, H, 0.3) for i, n in enumerate(order)}
panel = clip.box(W + 0.36, 6 * STEP + 0.16, PANEL, LINE, x=LX, y=ly(2.5), z=Z_PANEL, radius=0.1)
panel.show(0.3)
for i, n in enumerate(order):
    chips[n].show(0.4 + 0.05 * i)
tag(clip, 0.7, "last used", LX + W / 2 + 0.3, ly(0), MUTED, 0.19)
tag(clip, 0.75, "cold end:", LX + W / 2 + 0.3, ly(5) + 0.15, MUTED, 0.19)
tag(clip, 0.8, "evict here", LX + W / 2 + 0.3, ly(5) - 0.17, MUTED, 0.19)
backs = []
for j, y in enumerate((1.2, 0.05, -1.1)):
    b = clip.box(1.55, 0.6, PANEL, LINE, x=-6.45, y=y, z=Z_PANEL)
    clip.text("backend", 0, 0, 0.2, WHITE, "center", "medium", parent=b, z=0.1)
    b.show(0.5 + 0.08 * j)
    backs.append(b)

# --- right: the clock ---------------------------------------------------------
ck = Clock(clip, 3.85, 0.0, r=1.95)
for i, (n, u) in enumerate([(7, 2), (2, 0), (9, 1), (4, 4), (1, 2), (6, 0)]):
    ck.fill(i, n, u)
ck.show(0.45, hand=False)

# --- hits: 7, 4, 4 ---------------------------------------------------------------
def lru_hit(t, n, b, dur=0.7):
    global order
    i = order.index(n)
    a = clip.line((-5.65, backs[b].y), (LX - W / 2 - 0.2, ly(i)), RED, 0.03)
    a.draw(t, 0.25)
    chips[n].flash(t + 0.2, RED, hold=dur + 0.1)
    new = [n] + [m for m in order if m != n]
    p = chips[n]
    if i:
        clip.sfx(t + 0.4, "whoosh")
        p.move(t + 0.35, x=LX - 0.55, dur=0.18)
        p.move(t + 0.45, y=ly(0), dur=dur * 0.7, ease="inout")
        p.move(t + 0.45 + dur * 0.62, x=LX, dur=0.2)
        for m in new[1:i + 1]:
            chips[m].go(t + 0.5, LX, ly(new.index(m)), dur=dur * 0.55)
            chips[m].flash(t + 0.5, RED, hold=0.35)
    a.unwind(t + 0.45, 0.25)
    order = new

t1, t2, t3 = 2.0, 5.0, 7.6
lru_hit(t1 + 0.3, 7, 0)
clip.sfx(t1 + 1.9, "confirm")
ck.hit(t1 + 1.9, 0, sfx=None)
lru_hit(t2 + 0.2, 4, 1)
ck.hit(t2 + 1.3, 3)
lru_hit(t2 + 1.9, 4, 2)
cap = tag(clip, t3 + 0.2, "stays at 5, the highest count", 3.85, -2.85, GREEN, 0.2, "center")
ck.hit(t3 + 0.1, 3)

n1 = tag(clip, t1 + 1.3, "3 pages shifted for 1 hit", -4.35, -3.05, RED, 0.2, "center", sfx="note")
n2 = tag(clip, t3 + 2.0, "0 pages moved", 3.85, 0.17, GREEN, 0.23, "center", "bold", sfx="note")
n3 = tag(clip, t3 + 2.1, "for 3 hits", 3.85, -0.2, MUTED, 0.17, "center")
n1.fade(t2, 0.0, 0.3)
tag(clip, t3 + 1.9, "a hit reorders a list all backends share", -4.0, -3.05, RED, 0.2, "center")

clip.steps([
    (0.5, "LRU: a list ordered by last use, evict from the cold end"),
    (t1, "a hit on page 7: LRU has to move it in the shared list"),
    (t1 + 1.6, "PostgreSQL only raises a usage count: 2 to 3"),
    (t2, "a hit on page 4: moved in the list, counted in the clock"),
    (t3, "the count goes up to 5 at most, so busy pages stand out"),
    (t3 + 1.9, "LRU moves pages on a hit, the clock only changes a counter"),
])
clip.finish(hold=2.0)
