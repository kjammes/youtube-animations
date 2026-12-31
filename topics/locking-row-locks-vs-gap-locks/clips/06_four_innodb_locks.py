"""06 · The four kinds of InnoDB row locks on one index: record, gap, next-key
and insert intention.

Article: "InnoDB: the lock is on an index record" (the figure and table of the
four kinds; the modes as performance_schema.data_locks shows them).
"""
from lockview import *

clip = Clip("06_four_innodb_locks", "InnoDB: four kinds of locks", number=6)
XS = {1: -2.95, 2: -0.9, 3: 1.15, 4: 3.25, 6: 5.35}
LY = 2.15
line = IndexLine(clip, LY, XS, w=1.25, x0=-4.1, x1=7.3)
line.show(0.15)
cap = clip.text("index records", -7.35, LY + 0.17, 0.26, WHITE, weight="bold")
cap2 = clip.text("in key order", -7.35, LY - 0.2, 0.2, MUTED)
cap.show(0.3)
cap2.show(0.35)

ROWS = [0.75, -0.38, -1.5, -2.62]
T = [1.0, 3.3, 5.6, 7.9]
clip.steps([
    (T[0], "record lock: one index record"),
    (T[1], "gap lock: the space between two records, and no record"),
    (T[2], "next-key lock: a record and the gap before it"),
    (T[3], "insert intention: an INSERT asks for the gap it will fill"),
    (T[3] + 2.0, "it waits while another transaction has a lock on that gap"),
])

# guides: where record 3 and record 6 begin and end
for i, x in enumerate([XS[3] - 0.625, XS[3] + 0.625, XS[6] - 0.625, XS[6] + 0.625]):
    g = clip.line((x, LY - 0.6), (x, -3.15), LINE, 0.018, z=Z_BG + 0.5)
    g.draw(0.9 + 0.04 * i, 0.5)


def kind(k, name, mode, span, body, color=HELD):
    """Show the lock on the line, then slide it down into its own row."""
    t, y = T[k], ROWS[k]
    a = clip.text(name, -7.35, y + 0.17, 0.26, WHITE, weight="bold")
    b = clip.text(mode, -7.35, y - 0.2, 0.2, MUTED)
    a.rise(t + 0.15)
    b.rise(t + 0.25)
    span.show(t + 0.3)
    clip.sfx(t + 1.0, "whoosh")
    span.move_y(t + 1.0, y, 0.55)
    for x, part in body:
        clip.text(part, x, y, 0.21, color, "center", "bold", z=Z_TEXT + 0.3).show(t + 1.45)


kind(0, "record lock", "X,REC_NOT_GAP", line.record_lock(3), [(XS[3], "record 3")])
kind(1, "gap lock", "X,GAP", line.gap_lock(3, 6), [(XS[4], "gap (3, 6)")])
kind(2, "next-key lock", "X", line.next_key(3, 6), [(XS[4], "gap (3, 6)"), (XS[6], "record 6")])

# the insert intention lock meets a gap lock that is still held
t, y = T[3], ROWS[3]
held = line.gap_lock(3, 6)
held.show(t + 0.1)
a = clip.text("insert intention lock", -7.35, y + 0.17, 0.26, WHITE, weight="bold")
b = clip.text("X,GAP,INSERT_INTENTION", -7.35, y - 0.2, 0.2, MUTED)
a.rise(t + 0.15)
b.rise(t + 0.25)
want = line.gap_lock(3, 6, WAIT)
for i in (want.fill, want.edge):
    i.obj.location.y = y
want.y = y
want.show(t + 1.0)
four = line.make(4, y=LY + 1.2, stroke=WAIT)
four.pop(t + 0.6)
four.move(t + 2.05, y=LY + 0.9, dur=0.25, ease="in")
four.move(t + 2.3, y=LY + 1.2, dur=0.45, ease="out")
clip.sfx(t + 2.3, "error")
w = clip.text("waits for the gap", XS[4], y, 0.21, WAIT, "center", "bold", z=Z_TEXT + 0.3)
w.rise(t + 2.5)
held.fill.fade(t + 2.3, 0.22, 0.12)
held.fill.fade(t + 2.6, 0.09, 0.4)

clip.finish(hold=2.2)
