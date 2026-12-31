"""16 · After a restart: shared buffers start empty, the buffer pool is reloaded from a dump of page addresses.

Article: "What else lives around the cache", the row "After a restart". Eight frames, so that 25% is two pages.
"""
from cacheview import *

clip = Clip("16_after_a_restart", "after a restart", number=16)
engines(clip, 0.15, y=3.35, sub_left="shared buffers", sub_right="buffer pool")
LX, RX = -7.3, 0.55
kw = dict(n=8, w=0.76, h=0.72, gap=0.105, size=0.26, usage=False, usize=0.17)
PGP, INP = [1, 2, 3, 9, 6, 11, 4, 8], [3, 2, 1, 7, 9, 5, 12, 10]
a = FrameRow(clip, LX, 2.25, **kw)
b = FrameRow(clip, RX, 2.25, **kw)
for f, ps in ((a, PGP), (b, INP)):
    for i, n in enumerate(ps):
        f.fill(i, n, hot=n in HOT)
        f.lab[i].obj.data.body = "free"
        f.lab[i].body = "free"
    for bx in f.box:
        bx.show(0.2)
    for i, p in enumerate(f.page):
        p.show(0.3 + 0.04 * i)
clip.sfx(0.2, "appear")
os_ = PageRow(clip, LX, 0.25, pages=[9, 6, 11, 4, 8, 1, 2, 3], w=0.76, h=0.56, gap=0.105, size=0.23, slots=8,
              title="OS page cache")
os_.show(0.5)
dump = clip.box(6.8, 0.75, PANEL, LINE, x=RX + 3.4, y=0.2, z=Z_PANEL)
dl = clip.text("dump file", RX + 0.02, 0.8, 0.2, WHITE, weight="bold")
dn = clip.text("page addresses, no page contents", RX + 1.3, 0.8, 0.184, MUTED)
disks = [PageRow(clip, x, -2.65, w=0.47, h=0.46, gap=0.102, size=0.19, title="on disk") for x in (LX, RX)]
for d in disks:
    d.show(0.5)

# shutdown: InnoDB writes the addresses of the hottest 25%
t = 2.0
dump.show(t); dl.show(t); dn.show(t)
hb = clip.bracket(b.x0, b.pts[1][0] + b.w / 2, 2.76, None, color=BLUE)
hb.show(t + 0.2)
hl = tag(clip, t + 0.2, "hottest 25%", b.pts[1][0] + b.w / 2 + 0.15, 2.8, BLUE, 0.19, weight="bold")
addr = []
for k, n in enumerate((3, 2)):
    p = clip.pill("→ page %d" % n, b.pts[k][0], 2.25, 0.21, BLUE, BG)
    p.show(t + 0.6 + 0.35 * k, 0.1)
    p.move(t + 0.65 + 0.35 * k, y=0.2, dur=0.6, ease="inout")
    p.move(t + 0.65 + 0.35 * k, x=RX + 1.0 + 1.7 * k, dur=0.6, ease="inout")
    clip.sfx(t + 1.1 + 0.35 * k, "row")
    addr.append(p)

# restart
t = 4.3
rs = clip.pill("restart", 0.0, 1.25, 0.26, RED, BG)
rs.pop(t, sfx="error")
hb.fade(t + 0.2, 0.0, 0.3); hl.fade(t + 0.2, 0.0, 0.3)
clip.sfx(t + 0.5, "vanish")
for f in (a, b):
    for i, p in enumerate(f.page):
        p.fade(t + 0.4 + 0.03 * i, 0.0, 0.25)
        f.lab[i].fade(t + 0.6 + 0.03 * i, 1.0, 0.25)
rs.fade(t + 1.5, 0.0, 0.25)

# InnoDB reloads
t = 6.3
for k, n in enumerate((3, 2)):
    c = disks[1].copy(t + 0.4 + 0.5 * k, n, b.tw, b.th, 0.26, hot=True)
    b.put(t + 0.6 + 0.5 * k, k, c, dur=0.8)
    c.settle(t + 1.6 + 0.5 * k)
    addr[k].scale(t + 0.3 + 0.5 * k, 1.12, 0.15)
    addr[k].scale(t + 0.5 + 0.5 * k, 1.0, 0.2)
ip = clip.pill("warm-up at startup", RX + 6.8, -0.7, 0.2, GREEN, BG, align="right")
ip.pop(t + 1.9, sfx="confirm")

# PostgreSQL starts empty
t = 8.5
for i, bx in enumerate(a.box):
    bx.kids[1].tint(t + 0.2 + 0.03 * i, RED, 0.2)
    bx.kids[1].tint(t + 1.3, LINE, 0.4)
clip.sfx(t + 0.2, "mark")
o1 = tag(clip, t + 0.4, "survives this restart, but not a reboot", LX + 0.02, -0.4, GREEN, 0.19, sfx="note")

t = 10.4
pw = clip.pill("pg_prewarm", LX, -0.95, 0.2, WHITE, BG, align="left")
pw.pop(t + 0.1)
tag(clip, t + 0.2, "an extension", LX + pw.w + 0.15, -0.95, MUTED, 0.19)
for k, n in enumerate((1, 2, 3)):
    c = os_.copy(t + 0.4 + 0.22 * k, n, a.tw, a.th, 0.26, hot=True)
    a.put(t + 0.5 + 0.22 * k, k, c, dur=0.55)
    c.settle(t + 1.2 + 0.22 * k)

clip.steps([
    (0.3, "two warm caches: the hot pages are in memory"),
    (2.0, "at shutdown InnoDB writes down where its hottest pages are"),
    (4.3, "after a restart every frame is empty"),
    (6.3, "InnoDB reads the listed pages back in, by default"),
    (8.5, "PostgreSQL starts empty. The OS cache may still have pages"),
    (10.4, "pg_prewarm can load them before queries ask"),
])
clip.finish(hold=1.9)
