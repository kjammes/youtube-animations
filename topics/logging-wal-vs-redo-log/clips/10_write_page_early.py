"""10 · Writing a page whose log is not flushed: flush first, then write. An uncommitted row reaches disk (steal).

Article: "Writing pages: the rule at work" and "Steal". PostgreSQL's page, after: update id 2, commit, insert id 4.
LSNs from the widget: 1680, 1712, 1776.
"""
from animkit import *
from logview import *

clip = Clip("10_write_page_early", "writing a page before commit", number=10)
log = LogStrip(clip, -7.2, 1.85, 14.4, title="WAL", title_dy=1.1, size=0.22, lsn_size=0.21)
log.add(1680, "Heap / HOT_UPDATE", w=3.6)
log.add(1712, "Transaction / COMMIT", w=3.6)
log.add(1776, "Heap / INSERT", w=3.6, t=1.2)
log.show(0.2)
log.flush_mark(0.5, 1712, size=0.22)
for k in (1680, 1712):
    log.paint(0.62, k, GREEN, 0.05)

now = HEAP_ROWS[:1] + [(2, [2, 750, 751, 2, "invincible", 200]), HEAP_ROWS[2], (4, [4, 751, 0, 2, "invincible", 250])]
S = dict(size=0.24, row_h=0.42, width=6.3, capacity=5)
mem = Page(clip, -7.18, -0.05, HEAP_COLS, now, lsn=1680, title="heap page 0", where="in memory", **S)
disk = Page(clip, 0.88, -0.05, HEAP_COLS, HEAP_ROWS, lsn=1000, title="heap page 0", where="on disk", **S)
mem.show(0.3)
disk.show(0.4)
t1, t2, t3, t4, t5 = 0.7, 3.2, 5.4, 7.5, 10.0
clip.steps([
    (t1, "Rex Splode's insert isn't committed, and its log isn't flushed"),
    (t2, "now memory is needed: may this page go to disk? 1776 is past 1712"),
    (t3, "so the log is flushed first, up to LSN 1776"),
    (t4, "then the page is written"),
    (t5, "an uncommitted row on disk: this is steal, and the log makes it safe"),
])
mem.dirty(0.9, sfx=None)
mem.add(5, [5, 752, 0, 4, "rex splode", 400], t=1.2)
mem.set_lsn(1.6, 1776)

CY = mem.cy
wait = clip.pill("wait", 0, CY + 0.42, 0.26, RED, BG)
a = clip.arrow((-0.72, CY), (0.72, CY), color=RED, width=0.06, head=0.2)
a.draw(t2 + 0.3, 0.35)
wait.pop(t2 + 0.8, sfx="error")
mem.lsn.tint(t2 + 0.5, RED, 0.2).tint(t3 + 1.2, BLUE, 0.3)

log.flush(t3 + 0.3, 1776, 0.8)
go = clip.pill("go", 0, CY + 0.42, 0.26, GREEN, BG)
wait.hide(t3 + 1.2, 0.15)
go.pop(t3 + 1.25, sfx="confirm")
a.tint(t3 + 1.2, GREEN)

te = fly(clip, t4 + 0.3, (mem.cx, mem.cy), (disk.cx, disk.cy), mem.W, mem.H, dur=0.7)
disk.set(te, 2, "xmax", 751, GREEN, settle=0.9)
disk.add(4, [4, 751, 0, 2, "invincible", 250], t=te, flash=False)
disk.add(5, [5, 752, 0, 4, "rex splode", 400], t=te + 0.12, flash=False)
disk.set_lsn(te + 0.1, 1776)
mem.clean(te + 0.3)

disk.mark(t5 + 0.3, 5, RED, 0.06)
u = clip.pill("752 has not committed", disk.x0 + disk.W, -3.1, 0.22, RED, BG, align="right")
u.pop(t5 + 0.6)
clip.finish(hold=2.2)
