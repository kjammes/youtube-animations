"""08 · Cache pollution: a full scan through a cache with no defence pushes the hot pages out.

Article: "What a big scan does to each cache", the case with protection off (hot; hot; protect off; scan).
The model's list: 3 2 1 → 6 5 4 3 2 1 → 12 11 10 9 8 7.
"""
from cacheview import *

clip = Clip("08_cache_pollution", "cache pollution", number=8)
W, GAP, Y = 1.55, 0.16, 1.05
ls = Lru(clip, -(6 * W + 5 * GAP) / 2, Y, w=W, h=0.85, gap=GAP, size=0.4, split=False, lsize=0.24, pad=0.16)
ls.fill([3, 2, 1], hot=HOT)
ls.show(0.15)
tag(clip, 0.35, "a cache with no defence", ls.spans[0][0] + 0.04, Y + ls.H / 2 + 0.3, WHITE, 0.24, weight="bold")
tag(clip, 0.45, "every page read goes to the head", ls.spans[0][1] - 0.04, Y + ls.H / 2 + 0.3, MUTED, 0.2, "right")
disk = PageRow(clip, -4.96, -2.05, w=0.74, h=0.6, gap=0.1, size=0.26, title="accounts on disk",
               note="pages 1 to 3 are the hot ones", tsize=0.22)
disk.show(0.4)
cnt_l = tag(clip, 0.9, "hot pages in the cache:", -0.55, -0.45, MUTED, 0.24, "center")
cx = -0.55 + clip.text_w("hot pages in the cache:", 0.24) / 2 + 0.25
cnt = clip.text("3", cx, -0.45, 0.34, GREEN, weight="heavy", z=Z_FX)
cnt.rise(0.95)

sql = clip.sql(1.3, "SELECT sum(balance) FROM accounts;", prompt="sql>")
t = sql.t_done + 0.2           # ~2.9
scan = clip.outline(disk.w + 0.12, disk.h + 0.12, RED, 0.035, x=disk.place(0)[0], y=disk.y, z=Z_FX, radius=0.09)
scan.fade(t, 1.0, 0.1)
tn = t + 0.1
starts = {}
order = [3, 2, 1]
for n in range(1, 13):
    starts[n] = tn
    if n > 1:
        scan.move(tn - 0.08, x=disk.place(n - 1)[0], dur=0.14, ease="inout")
    clip.sfx(tn, "tick")
    if n <= 3:
        ls.chips[n].flash(tn, WHITE, hold=0.1, dur=0.05, back=0.15)
        tn += 0.3
        continue
    slow = 0.62 if n >= 7 else 0.45
    p = disk.copy(tn, n, W, 0.85, 0.4)
    if len(order) == 6:
        v = order.pop()
        ls.evict(tn + 0.05, v, dx=0.9, dur=0.25)
        if v in HOT:
            left = sum(1 for m in order if m in HOT)
            cnt = cnt.swap(tn + 0.2, str(left), GREEN if left else RED, sfx=None)
    ls.arrange(tn + 0.12, [None] + order, dur=0.26, skip=(None,))
    order.insert(0, n)
    ls.insert(tn + 0.1, p, 0, dur=0.3)
    p.settle(tn + 0.42, 0.15)
    tn += slow
scan.fade(tn, 0.0, 0.2)

# the next point lookups
t = tn + 0.3
for k, n in enumerate(HOT):
    m = clip.pill("miss", disk.place(n - 1)[0], -2.72, 0.19, RED, BG, pad=0.12)
    m.pop(t + 0.3 + 0.3 * k, sfx="error")
    disk.tiles[n].flash(t + 0.3 + 0.3 * k, RED, None)

clip.steps([
    (0.4, "pages 1 to 3 are the ones point lookups keep asking for"),
    (1.4, "now a query with no WHERE reads the whole table once"),
    (starts[4], "each page it reads takes a frame"),
    (starts[7], "soon that frame has to come from a page that was in use"),
    (starts[10] + 0.4, "the cache ends up with only the end of the table"),
    (t, "the scan won't read those again, and the hot pages are gone"),
])
clip.finish(hold=2.0)
