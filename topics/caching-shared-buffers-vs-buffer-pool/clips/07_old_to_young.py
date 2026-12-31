"""07 · A page in the old sublist becomes young only if it is read again after innodb_old_blocks_time.

Article: "InnoDB: the LRU list with a midpoint" (rules) and "What a big scan does" (the rows of one page are read in
quick succession). List order from the figure, after page 8 came in at the midpoint.
"""
from cacheview import *

clip = Clip("07_old_to_young", "how an old page becomes young", number=7)
W, GAP, MID, Y = 1.5, 0.16, 0.9, 1.35
ls = Lru(clip, -5.35, Y, w=W, h=0.85, gap=GAP, mid=MID, size=0.4, lsize=0.24, pad=0.16)
ls.fill([7, 2, 5, 1], [9, 4])
ls.show(0.15)

# the time axis: 0 to 1,600 ms
X0, X1, TY = -5.5, 5.5, -1.75
tx = lambda ms: X0 + (X1 - X0) * ms / 1600
early = clip.rect(tx(1000) - X0, 0.62, RED, x=X0, y=TY, z=Z_PANEL, anchor="left")
late = clip.rect(X1 - tx(1000), 0.62, GREEN, x=tx(1000), y=TY, z=Z_PANEL, anchor="left")
ax = clip.line((X0, TY - 0.31), (X1, TY - 0.31), MUTED, 0.03)
ax.draw(0.5, 0.6)
tag(clip, 2.8, "page 8 loaded: 0 ms", X0, TY - 0.62, MUTED, 0.2)
thr = clip.rect(0.04, 1.0, WHITE, x=tx(1000), y=TY + 0.02, z=Z_PANEL + 0.2)
tag(clip, 0.8, "time since it was loaded", X0, TY + 0.62, WHITE, 0.21, weight="bold")

# load page 8
t = 1.5
p = Page(clip, 8, ls.slot(4)[0], -0.35, W, 0.85, 0.4, z=Z_FX - 0.4)
p.pop(t + 0.1); p.flash(t + 0.4, RED, None)
ls.evict(t + 0.5, 4, dx=1.0)
ls.arrange(t + 0.75, [7, 2, 5, 1], [8, 9], skip=(8,))
ls.insert(t + 1.0, p, 4, 0.4)
p.settle(t + 1.6)
cur = clip.disc(0.13, WHITE, x=X0, y=TY - 0.31, z=Z_FX)
cur.pop(t + 1.3, sfx=None)

# the rows of the page, read in quick succession
t = 4.0
early.fade(t, 0.05, 0.3)
for k in range(5):
    ms = 12 + 26 * k
    tk = t + 0.3 + 0.3 * k
    cur.move(tk - 0.1, x=tx(ms), dur=0.1)
    b = clip.rect(0.05, 0.34, RED, x=tx(ms), y=TY + 0.02, z=Z_FX - 0.2)
    b.fade(tk, 1.0, 0.05)
    clip.sfx(tk, "tick")
    p.flash(tk, RED, hold=0.02, dur=0.05, back=0.15)
r1 = tag(clip, t + 1.2, "one read per row, all within moments", tx(150), TY + 0.02, RED, 0.2)
stay = clip.pill("stays in old", ls.slot(4)[0] + 0.05, Y - ls.H / 2 - 0.35, 0.21, RED, BG)
stay.pop(t + 1.8)

# the threshold
t = 6.7
thr.show(t + 0.1)
tag(clip, t + 0.15, "innodb_old_blocks_time: 1,000 ms", tx(1000), TY + 0.72, WHITE, 0.2, "center", sfx="note")
late.fade(t + 0.2, 0.05, 0.3)
cur.move(t + 0.4, x=tx(1300), dur=1.5, ease="linear")

# read again, late enough
t = 8.9
b = clip.rect(0.05, 0.34, GREEN, x=tx(1300), y=TY + 0.02, z=Z_FX - 0.2)
b.fade(t + 0.1, 1.0, 0.05)
clip.sfx(t + 0.1, "confirm")
tag(clip, t + 0.2, "read again", tx(1300) + 0.2, TY + 0.02, GREEN, 0.2, weight="bold")
stay.fade(t, 0.0, 0.2)
p.flash(t + 0.1, GREEN, None)
ls.to_head(t + 0.6, 8, [8, 7, 2, 5], [1, 9], lift=1.05, dur=1.0)
ls.chips[1].flash(t + 1.1, RED, 1.0)

t = 11.0
tag(clip, t + 0.2, "page 1 crosses the midpoint", ls.slot(4)[0], Y - ls.H / 2 - 0.55, MUTED, 0.2, "center", sfx="note")

clip.steps([
    (0.3, "page 8 comes from disk into the old sublist"),
    (4.0, "a query reads every row on it. That is still one visit"),
    (6.7, "the page has to stay for a while first: 1,000 ms by default"),
    (8.9, "read again after that, it moves to the head of young"),
    (11.0, "the old sublist was short now, so page 1 moved into it"),
])
clip.finish(hold=2.0)
