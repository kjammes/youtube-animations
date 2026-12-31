"""10 · InnoDB's defence: scan pages pass through the old sublist and out of the tail.

Article: "What a big scan does to each cache", the case "Big scan after the hot pages are warm" (hot; hot; scan).
Model: 3 2 1 → 3 2 1 / 5 4 → 3 2 1 5 / 6 4 → … → 3 2 1 5 / 12 11.
"""
from cacheview import *

clip = Clip("10_scan_midpoint", "InnoDB: the scan passes through old", number=10)
W, GAP, MID, Y = 1.5, 0.16, 0.9, 1.0
ls = Lru(clip, -5.35, Y, w=W, h=0.85, gap=GAP, mid=MID, size=0.4, lsize=0.24, pad=0.16)
ls.fill([3, 2, 1], hot=HOT)
ls.show(0.15)
mid = clip.rect(0.05, ls.H + 0.5, BLUE, x=ls.mid_x, y=Y, z=Z_FX - 0.6)
mid.show(0.5)
disk = PageRow(clip, -4.96, -2.3, w=0.74, h=0.6, gap=0.1, size=0.26, title="accounts on disk", tsize=0.22)
disk.show(0.4)

sql = clip.sql(0.9, "SELECT sum(balance) FROM accounts;", prompt="mysql>")
t = sql.t_done + 0.3
scan = clip.outline(disk.w + 0.12, disk.h + 0.12, RED, 0.035, x=disk.place(0)[0], y=disk.y, z=Z_FX, radius=0.09)
scan.fade(t, 1.0, 0.1)
young, old = [3, 2, 1], []
tn = t + 0.15
at, arr = {}, {}
for n in range(1, 13):
    at[n] = tn
    if n > 1:
        scan.move(tn - 0.1, x=disk.place(n - 1)[0], dur=0.14, ease="inout")
    clip.sfx(tn, "tick")
    if n <= 3:
        ls.chips[n].flash(tn, WHITE, hold=0.15, dur=0.06, back=0.2)
        tn += 0.36
        continue
    slow = 1.0 if n <= 7 else 0.6
    p = disk.copy(tn, n, W, 0.85, 0.4)
    p.move(tn + 0.05, y=-0.7, dur=0.3 * slow, ease="out")
    p.move(tn + 0.05, x=ls.slot(4)[0], dur=0.36 * slow, ease="inout")
    if len(young) + len(old) == 6:
        ls.evict(tn + 0.15 * slow, old.pop(), dx=1.0, dur=0.3)
    elif len(old) == 2:
        young.append(old.pop(0))           # free frames were left: the boundary moves
    ls.arrange(tn + 0.25 * slow, young, [None] + old, dur=0.25, skip=(None,))
    old.insert(0, n)
    ls.insert(tn + 0.45 * slow, p, 4, dur=0.25)
    p.settle(tn + 0.45 * slow + 0.3, 0.12)
    tn += 1.0 if n <= 7 else 0.68
scan.fade(tn, 0.0, 0.2)
n5 = tag(clip, at[6] + 0.7, "frames were still free, so page 5 slid over", ls.spans[0][1], Y - ls.H / 2 - 0.62, MUTED, 0.2, "right")
n5.fade(at[8], 0.0, 0.3)

t = tn + 0.1
for i, n in enumerate((3, 2, 1)):
    ls.chips[n].flash(t + 0.1 * i, WHITE, hold=0.15, dur=0.06, back=0.3)
ok = clip.pill("3 of 3 hot pages still cached", (ls.slot(0)[0] + ls.slot(2)[0]) / 2, Y - ls.H / 2 - 0.65, 0.23, GREEN, BG)
ok.pop(t + 0.2, sfx="confirm")

clip.steps([
    (0.4, "the hot pages were read twice, so they are young"),
    (at[1], "the scan finds them in the pool"),
    (at[4], "every page it reads from disk enters at the midpoint"),
    (at[7], "it reads all rows of a page at once: that keeps it old"),
    (at[9], "so scan pages pass through old and out of the tail"),
    (t, "the young sublist never gave up a hot page"),
])
clip.finish(hold=1.9)
