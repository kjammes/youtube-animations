"""09 · PostgreSQL's defence: a big scan gets its own ring of frames and reuses them.

Article: "What a big scan does to each cache", the case "Big scan after the hot pages are warm" (hot; hot; scan).
Model: pages 4 and 5 take the free frames 3 and 4, pages 6 to 12 reuse them in turn. End: 1:2 2:2 3:2 12:1 11:1, one free.
"""
from cacheview import *

clip = Clip("09_scan_ring", "PostgreSQL: a ring of frames for the scan", number=9)
ck = Clock(clip, -3.75, -0.5, r=2.05, w=1.35, h=1.05, size=0.34, usize=0.2)
for i in range(3):
    ck.fill(i, i + 1, 2, hot=True)
ck.show(0.15, hand=False)
tag(clip, 0.5, "shared", -3.75, -0.32, WHITE, 0.22, "center", "bold")
tag(clip, 0.5, "buffers", -3.75, -0.66, WHITE, 0.22, "center", "bold")
disk = PageRow(clip, 1.0, 1.3, w=1.15, h=0.62, gap=0.16, vgap=0.18, size=0.28, cols=4, title="accounts on disk", note="12 pages",
               tsize=0.23)
disk.show(0.4)

sql = clip.sql(0.9, "SELECT sum(balance) FROM accounts;")
t = sql.t_done + 0.3        # ~2.5

# the ring: two frames, empty so far
rings = []
tr = t
rl = clip.pill("scan ring: 2 frames", 1.0, -1.5, 0.23, WHITE, BG, align="left")
rl.pop(tr + 0.3)
tag(clip, tr + 0.6, "a real one is about 256 kB: 32 frames", 1.02, -1.98, MUTED, 0.2)
for i in (3, 4):
    x, y = ck.pts[i]
    rings.append(clip.outline(ck.w + 0.16, ck.h + 0.16, WHITE, 0.05, x=x, y=y, z=Z_FX - 0.6, radius=0.13))

t = tr + 2.1
scan = clip.outline(disk.w + 0.12, disk.h + 0.12, RED, 0.035, x=disk.place(0)[0], y=disk.place(0)[1], z=Z_FX, radius=0.09)
scan.fade(t, 1.0, 0.1)
tn = t + 0.15
at = {}
for n in range(1, 13):
    at[n] = tn
    if n > 1:
        x, y = disk.place(n - 1)
        scan.move(tn - 0.1, x=x, y=y, dur=0.14, ease="inout")
    clip.sfx(tn, "tick")
    if n <= 3:
        ck.page[n - 1].flash(tn, WHITE, hold=0.15, dur=0.06, back=0.2)
        tn += 0.36
        continue
    f = 3 if n % 2 == 0 else 4
    p = disk.copy(tn, n, ck.tw, ck.th, 0.34)
    if n in (4, 5):
        rings[f - 3].fade(tn + 0.35, 1.0, 0.15)
        ck.put(tn + 0.05, f, p, 1, dur=0.5)
        p.settle(tn + 0.6, 0.2)
        tn += 0.85
    else:
        ck.evict(tn + 0.05, f, dy=-0.55 if f == 3 else 0.0, dx=0.0 if f == 3 else -0.6, dur=0.3)
        x, y = ck.slot(f)
        p.go(tn + 0.1, x, y, 0.4)
        ck.page[f] = p
        clip.sfx(tn + 0.4, "row")
        p.settle(tn + 0.52, 0.15)
        tn += 0.55
scan.fade(tn, 0.0, 0.2)

t = tn + 0.2
for i in range(3):
    ck.page[i].flash(t + 0.1 * i, WHITE, hold=0.15, dur=0.06, back=0.3)
ok = clip.pill("3 of 3 hot pages still cached", 1.0, -2.65, 0.23, GREEN, BG, align="left")
ok.pop(t + 0.2, sfx="confirm")

clip.steps([
    (0.4, "pages 1 to 3 are hot: read twice, usage count 2"),
    (tr, "the table is over 1/4 of shared buffers: the scan gets a ring"),
    (at[1], "pages it finds in the cache are used as they are"),
    (at[4], "two free frames become its ring"),
    (at[6], "from here on it reuses its own two frames, over and over"),
    (t, "no hot page lost its frame, and their counts are still 2"),
])
clip.finish(hold=2.0)
