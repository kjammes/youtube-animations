"""01 · A change in memory is not a change on disk.

Article: "A change in memory is not a change on disk". The page is changed in memory only, the client
is told "committed", the power fails and the committed change is gone.
"""
from animkit import *
from logview import *

clip = Clip("01_not_on_disk", "a change in memory is not on disk", number=1)
M, D = regions(clip, 0.15, y0=2.45)
S = dict(size=0.32, row_h=0.6, pad=0.24, capacity=3)
W = sum(n * clip.ADV * 0.32 + 2 * 0.24 for _, n, _ in ROW_COLS)
mem = Page(clip, M.cx - W / 2, 0.8, ROW_COLS, ROWS, title="data page", **S)
disk = Page(clip, D.cx - W / 2, 0.8, ROW_COLS, ROWS, title="data page", where="table file", **S)
disk.show(0.35)

sql = clip.sql(0.9, "UPDATE accounts SET balance = 250 WHERE id = 2;", prompt="sql>")
t = 1.5
t2 = sql.t_done + 1.9
t3 = t2 + 1.9
t4 = t3 + 2.1
t5 = t4 + 2.5
clip.steps([
    (t - 0.35, "the page is read into memory and changed there"),
    (t2, "the client commits, and is told it worked"),
    (t3, "the power fails before the page is written back"),
    (t4, "after the restart only the disk copy is left: balance 200"),
    (t5, "both databases solve this the same way: log the change first"),
])

# 1. read, then change
fly(clip, t - 0.2, (disk.cx, disk.cy), (mem.cx, mem.cy), mem.W, mem.H, dur=0.55)
mem.show(t + 0.3)
tc = sql.t_done + 0.15
mem.set(tc, 2, "balance", 250, RED)
mem.flash(tc, 2, hold=None)
mem.dirty(tc + 0.25)
disk.rows[2]["cells"][2].tint(tc + 0.4, AMBER, 0.3)
old = clip.note(tc + 0.6, "old balance", disk.x0 + disk.W + 0.02, disk.y0 - disk.H - 0.3, 0.22, AMBER, "right")

# 2. commit
sql.fade(t2 - 0.05, 0.0, 0.2)
c = clip.sql(t2 + 0.15, "COMMIT;", prompt="sql>", x=-1.75)
ok = clip.pill("committed ✓", 0.35, 3.15, 0.26, GREEN, BG, align="left")
ok.pop(c.t_done + 0.35, sfx="confirm")

# 3. crash
crash(clip, t3 + 0.2, M.cx, -0.475, 7.2, 5.85, hold=1.7)
mem.lose(t3 + 0.35)

# 4. the disk copy
gone = clip.text("nothing left", mem.cx, mem.cy, 0.26, DIM, "center", "medium", z=Z_FX)
gone.rise(t4 + 0.1)
disk.flash(t4 + 0.2, 2, AMBER, 0.06, hold=None)
lost = clip.pill("a committed change is gone", D.cx, -2.2, 0.26, RED, BG)
old.hide(t4 + 0.2)
lost.pop(t4 + 0.9, sfx="error")
ok.kids[0].tint(t4 + 0.9, DIM, 0.4)

clip.finish(hold=2.4)
