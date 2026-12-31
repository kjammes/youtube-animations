"""04 · The LSN: a position in the log, on every page, and the flushed LSN. The write-ahead rule is one comparison.

Article: "Log sequence numbers". Numbers from the widget: an update ends at LSN 1680, its commit at 1712.
"""
from animkit import *
from logview import *

clip = Clip("04_lsn", "log sequence numbers", number=4)
log = LogStrip(clip, -7.2, 1.7, 14.4, title="log", title_dy=1.1, size=0.22, lsn_size=0.22)
log.show(0.2)
page = Page(clip, -7.18, -0.55, HEAP_COLS, HEAP_ROWS, lsn=1000, title="heap page 0", where="in memory", capacity=4,
            size=0.27, row_h=0.45, width=6.5)
page.show(0.4)

card = clip.box(6.2, 2.75, PANEL, LINE, 0.025, x=4.1, y=-1.72, radius=0.12)


def fact(y, name, value, color, t):
    a = clip.text(name, 1.35, y, 0.25, MUTED, weight="medium", z=Z_FX)
    b = clip.text(value, 6.85, y, 0.3, color, "right", "bold", z=Z_FX)
    a.rise(t)
    b.rise(t + 0.05)
    return b


card.show(0.5)
end = fact(-0.8, "end of the log", "1000", WHITE, 0.6)
t1, t2, t3, t4, t5 = 0.8, 3.0, 5.2, 7.2, 9.7
clip.steps([
    (t1, "an LSN is a byte position in the log. It only grows"),
    (t2, "a page keeps the LSN of the last record that changed it"),
    (t3, "the flushed LSN: everything before it is on disk"),
    (t4, "may the page be written? Its LSN is past the flushed LSN"),
    (t5, "after a flush the same comparison says yes"),
])

# 1. a change makes a record
page.set(t1 + 0.4, 2, "xmax", 751, RED, settle=2.2)
page.add(4, [4, 751, 0, 2, "invincible", 250], t=t1 + 0.5)
log.add(1680, "Heap / HOT_UPDATE", w=3.4, t=t1 + 0.9)
end = end.swap(t1 + 1.2, "1680", WHITE)

# 2. stamped on the page
lx, ly = page.lsn_xy()
a = clip.arrow((log.right(1680) - 0.1, log.y - 0.75), (lx, ly + 0.25), (0, -0.5), (0, 0.4), color=BLUE)
a.draw(t2 + 0.3, 0.5)
page.set_lsn(t2 + 0.7, 1680)
page.dirty(t2 + 1.0)
fact(-1.3, "page LSN", "1680", BLUE, t2 + 0.9)
a.unwind(t3 - 0.1)

# 3. flushed
log.flush_mark(t3 + 0.2, size=0.22)
fl = fact(-1.8, "flushed LSN", "1000", GREEN, t3 + 0.4)

# 4. the comparison
no = clip.pill("not yet: its log record is only in memory", 4.1, -2.6, 0.22, RED, BG)
no.pop(t4 + 0.8, sfx="error")

# 5. commit flushes
log.add(1712, "Transaction / COMMIT", w=3.4, t=t5 + 0.1)
end.swap(t5 + 0.3, "1712", WHITE)
log.flush(t5 + 0.7, 1712, dur=0.7)
fl.swap(t5 + 1.3, "1712", GREEN)
no.hide(t5 + 1.3, 0.2)
yes = clip.pill("yes: the log covers it", 4.1, -2.6, 0.22, GREEN, BG)
yes.pop(t5 + 1.6, sfx="confirm")
card.kids[1].tint(t5 + 1.6, GREEN, 0.3)

clip.finish(hold=2.2)
