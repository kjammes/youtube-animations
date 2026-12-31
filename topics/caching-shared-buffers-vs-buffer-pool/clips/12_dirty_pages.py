"""12 · A write changes the cached page only. The page is dirty until it is written to its file.

Article: "Dirty pages", the case "hot; write 2; write 3". InnoDB's list: 2 3 1, then 3 2 1. Flush list: 2, 3.
"""
from cacheview import *

clip = Clip("12_dirty_pages", "a write makes a page dirty", number=12)
engines(clip, 0.15, y=2.5, sub_left="shared buffers", sub_right="buffer pool")
LX, RX = -7.3, 0.55
Y = 1.15
fr = FrameRow(clip, LX, Y, w=1.03, h=0.85, gap=0.12, size=0.3, usage=False, usize=0.18)
for i, n in enumerate(HOT):
    fr.fill(i, n)
    fr.lab[i].obj.data.body = ""
ls = Lru(clip, RX, Y, w=0.96, h=0.65, gap=0.1, mid=0.38, size=0.3, ends=False, pad=0.1, lsize=0.18)
ls.fill([3, 2, 1])
tag(clip, 0.3, "frames", LX + 0.02, Y + 0.65, WHITE, 0.18, weight="bold")
fr.show(0.2); ls.show(0.3)
dl = PageRow(clip, LX, -2.35, w=0.47, h=0.46, gap=0.102, size=0.19, title="on disk", hot=())
dr = PageRow(clip, RX, -2.35, w=0.47, h=0.46, gap=0.102, size=0.19, title="on disk", hot=())
dl.show(0.4); dr.show(0.45)

sql = clip.sql(1.0, "UPDATE accounts SET balance = 250 WHERE id = 2;", prompt="sql>", size=0.25, y=3.25)
t = sql.t_done + 0.25          # ~3.0

# the row changes in the cached copy
pl, pr = fr.page[1], ls.chips[2]
for p, d in ((pl, 0.3), (pr, 0.4)):
    p.flash(t + d, RED, hold=0.9)
ls.to_head(t + 0.5, 2, [2, 3, 1], lift=0.0001, dur=0.6)
bl = tag(clip, t + 0.5, "balance 250", fr.slot(1)[0], Y - 0.68, RED, 0.18, "center")
br = tag(clip, t + 1.1, "balance 250", ls.slot(0)[0] + 0.12, Y - 0.68, RED, 0.18, "center")

# the file still has the old value
t2 = t + 1.9
for r, p in ((dl, pl), (dr, pr)):
    r.tiles[2].flash(t2 + 0.1, AMBER, None)
    p.dirty(t2 + 0.5)
ol = tag(clip, t2 + 0.2, "still 200", dl.pos(2)[0], -2.86, AMBER, 0.18, "center")
or_ = tag(clip, t2 + 0.25, "still 200", dr.pos(2)[0], -2.86, AMBER, 0.18, "center")
clip.sfx(t2 + 0.5, "mark")

# how each engine keeps track
t3 = t + 4.0
FY = -0.72
tag(clip, t3 + 0.2, "a dirty flag on the buffer", LX + 0.02, 0.08, WHITE, 0.2, weight="bold")
tag(clip, t3 + 0.3, "no order: found by scanning the buffers", LX + 0.02, -0.26, MUTED, 0.19)
scan = clip.outline(fr.w + 0.1, fr.h + 0.1, WHITE, 0.035, x=fr.pts[0][0], y=Y, z=Z_FX, radius=0.1)
tag(clip, t3 + 1.0, "a dirty flag and a flush list", RX + 0.0, 0.08, WHITE, 0.2, weight="bold")
tag(clip, t3 + 1.1, "oldest change first", RX + 0.0, -0.26, MUTED, 0.19)
fx = lambda i: RX + 0.4 + i * 0.95
def flush_entry(t, n, i):
    p = Page(clip, n, ls.chips[n].x, Y, 0.8, 0.48, 0.24, dirty=True, z=Z_FX - 0.8)
    p.fade(t, 1.0, 0.1)
    p.go(t + 0.05, fx(i), FY - 0.08, 0.5)
    clip.sfx(t + 0.4, "row")
flush_entry(t3 + 1.3, 2, 0)
scan.fade(t3 + 0.3, 1.0, 0.1)
for i in range(1, 6):
    scan.move(t3 + 0.35 + 0.2 * i, x=fr.pts[i][0], dur=0.15, ease="inout")
    clip.sfx(t3 + 0.35 + 0.2 * i, "tick")
scan.fade(t3 + 1.7, 0.0, 0.2)

# a second page
t4 = t + 6.3
bl.fade(t4, 0.0, 0.2); br.fade(t4, 0.0, 0.2)
fr.page[2].flash(t4 + 0.2, RED, hold=0.6); fr.page[2].dirty(t4 + 0.6)
ls.chips[3].flash(t4 + 0.2, RED, hold=0.8)
ls.to_head(t4 + 0.2, 3, [3, 2, 1], lift=0.0001, dur=0.6)
ls.chips[3].dirty(t4 + 0.9)
flush_entry(t4 + 1.0, 3, 1)
for r in (dl, dr):
    r.tiles[3].flash(t4 + 0.7, AMBER, None)

t5 = t + 8.3
for x in (L_X1 - 0.15, R_X1 - 0.12):
    g = clip.box(2.5, 0.5, PANEL, GREEN, x=x - 1.25, y=FY - 0.08, z=Z_PANEL)
    clip.text("log: written first", 0, 0, 0.18, GREEN, "center", "medium", parent=g, z=0.1)
    g.pop(t5 + 0.3, sfx="confirm")
clip.steps([
    (1.1, "a row on page 2 is updated. The page is in memory"),
    (t, "the change is made in the cached copy"),
    (t2, "the file still has the old row: the page is now dirty"),
    (t3, "PostgreSQL flags the buffer, InnoDB also keeps a list"),
    (t4, "a row on page 3 is updated: it goes behind page 2"),
    (t5, "the log makes the change durable. The page is written later"),
])
clip.finish(end=t5 + 2.4)
