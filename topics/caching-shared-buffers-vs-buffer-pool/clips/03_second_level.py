"""03 · Look up page 7 after a scan: a miss in both engines, but PostgreSQL finds it in the OS cache.

Article: "Where each page can be", the case "Page 7, evicted from both but still in the OS cache" (scan; lookup 7).
States from the widget's model: shared buffers 11 12, OS cache 5-12, buffer pool 2 3 4 5 / 12 11.
"""
from cacheview import *

clip = Clip("03_second_level", "a miss that the OS cache answers", number=3)
engines(clip, 0.15, y=3.3, sub_right="buffer pool")
LX, RX = -7.3, 0.55

fr = FrameRow(clip, LX, 1.75, w=1.03, h=0.85, gap=0.12, size=0.28, usage=False, usize=0.18)
for i, n in enumerate([11, 12]):
    fr.fill(i, n)
    fr.lab[i].body = fr.lab[i].obj.data.body = ""
osc = PageRow(clip, LX, -0.25, pages=range(5, 13), w=0.74, h=0.56, gap=0.115, size=0.24, hot=(), slots=8)
dl = PageRow(clip, LX, -2.65, w=0.47, h=0.44, gap=0.102, size=0.18, title="on disk", hot=())
ls = Lru(clip, RX, 1.75, w=0.96, h=0.65, gap=0.1, mid=0.38, size=0.28, ends=False, pad=0.12)
ls.fill([2, 3, 4, 5], [12, 11])
dr = PageRow(clip, RX, -2.65, w=0.47, h=0.44, gap=0.102, size=0.18, title="on disk", hot=())
tag(clip, 0.35, "shared buffers", LX + 0.02, 2.42, WHITE, 0.2, weight="bold")
tag(clip, 0.45, "OS page cache", LX + 0.02, 0.27, WHITE, 0.2, weight="bold")
gone = clip.box(6.85, 0.56, None, LINE, x=RX + 6.85 / 2 - 0.05, y=-0.25, z=Z_PANEL)
clip.text("no OS cache in between (O_DIRECT)", 0, 0, 0.19, MUTED, "center", parent=gone, z=0.1)
gone.show(0.5)

# the scan that has just run
clip.sfx(0.3, "appear")
for b in fr.box + ls.parts + ls.labels + ls.empties + osc.outl:
    b.show(0.3)
dl.show(0.4, 0.0); dr.show(0.4, 0.0)
for i in range(2, 6):
    fr.lab[i].show(0.4)
T0, DT = 1.1, 0.13
for row in (dl, dr):
    s = clip.outline(row.w + 0.1, row.h + 0.1, RED, 0.03, x=row.place(0)[0], y=row.y, z=Z_FX, radius=0.08)
    s.fade(T0, 1.0, 0.1)
    for n in range(2, 13):
        s.move(T0 + DT * (n - 1), x=row.place(n - 1)[0], dur=DT * 0.8, ease="inout")
    s.fade(T0 + DT * 12, 0.0, 0.2)
for n in range(1, 13):
    tn = T0 + DT * n
    clip.sfx(tn, "tick")
    if n in osc.tiles:
        osc.tiles[n].show(tn, 0.2)
    if n in ls.chips:
        ls.chips[n].show(tn, 0.2)
    if n >= 11:
        fr.page[n - 11].show(tn, 0.2)

# the lookup misses
t = 3.6
q = clip.pill("look up dupli-kate, page 7", 0.0, 0.85, 0.24, WHITE, BG)
q.pop(t)
t = 5.3
m1 = clip.pill("miss", fr.x1, 2.42, 0.2, RED, BG, align="right")
m2 = clip.pill("miss", ls.slot(3)[0] + 0.5, 2.42, 0.2, RED, BG, align="right")
m1.pop(t + 0.1, sfx="error"); m2.pop(t + 0.15, sfx=None)
q.hide(t + 0.6)

# PostgreSQL: one level down
t = 6.9
osc.tiles[7].flash(t + 0.1, GREEN, None)
p = osc.copy(t + 0.5, 7, fr.tw, fr.th, 0.28, color=GREEN, hot=False)
fr.put(t + 0.6, 2, p, dur=0.7)
p.settle(t + 1.8)
nd = clip.pill("no disk read", fr.x1, 0.27, 0.2, GREEN, BG, align="right")
nd.pop(t + 1.3, sfx="confirm")

# InnoDB: the disk
t = 9.2
gone.fade(t, 0.3, 0.3)
p = dr.copy(t + 0.1, 7, ls.w, ls.h, 0.28, hot=False)
p.move(t + 0.4, y=0.75, dur=1.0, ease="inout")
p.move(t + 0.4, x=ls.slot(4)[0], dur=1.0, ease="inout")
ls.evict(t + 1.2, 11, dx=0.0, dy=-0.8)
ls.arrange(t + 1.4, [2, 3, 4, 5], [7, 12], dur=0.3, skip=(7,))
ls.insert(t + 1.65, p, 4, dur=0.35)
p.settle(t + 2.4)
rd = clip.pill("1 disk read", ls.x1 + 0.1, -2.2, 0.2, RED, BG, align="right")
rd.pop(t + 0.6, sfx=None)

clip.steps([
    (0.4, "a scan has just read all 12 pages of the table"),
    (3.6, "page 7 was evicted from both databases' own caches"),
    (5.3, "so the lookup is a miss in both"),
    (6.9, "PostgreSQL asks the OS, and the OS cache still has the page"),
    (9.2, "InnoDB has no second level: the same miss goes to the disk"),
])
clip.finish(hold=2.2)
