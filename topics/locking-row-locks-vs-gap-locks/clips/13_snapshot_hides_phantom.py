"""13 · PostgreSQL lets the insert in, but A does not see it: the snapshot of
REPEATABLE READ covers the whole transaction.

Article: "Ranges and gaps" (PostgreSQL, REPEATABLE READ).
"""
from lockview import *

clip = Clip("13_snapshot_hides_phantom", "PostgreSQL hides the insert", number=13)
level(clip, 0.2, "PostgreSQL, REPEATABLE READ")
A = Lane(clip, "A", -7.4, slots=4).show(0.15)
B = Lane(clip, "B", 0.2, slots=4).show(0.25)
XS = {1: -3.6, 2: -1.55, 3: 0.5, 4: 2.55, 6: 4.6}
Y1, Y2 = -0.35, -2.4
line = IndexLine(clip, Y1, XS, x0=-4.6, x1=5.6, gap_labels=False)
line.show(0.35)


def name(y, a, b, t, color=WHITE):
    clip.text(a, -7.3, y + 0.17, 0.26, color, weight="bold").rise(t)
    clip.text(b, -7.3, y - 0.2, 0.2, MUTED).rise(t + 0.08)


name(Y1, "the table", "rows as they are now", 0.45)
sa = A.run(0.8, 0, RANGE, inline=True)
t = sa.t_done + 0.1
sb = B.run(t + 3.0, 1, INS4, inline=True)
r = sb.t_done + 0.1
tC = r + 1.4
sc = B.run(tC, 2, "COMMIT")
s2 = A.run(tC + 0.9, 3, RANGE, inline=True)
q = s2.t_done + 0.1
clip.steps([
    (t - 0.5, "A's first statement takes the snapshot for the transaction"),
    (t + 1.5, "A locks tuples 2 and 3. A gap has nothing to lock"),
    (r - 0.2, "B inserts id 4 and commits, without waiting"),
    (tC + 0.8, "A runs the query again and reads through its snapshot"),
    (q + 0.6, "id 4 committed after the snapshot: two rows, no phantom"),
])

# the snapshot is a copy of what is committed now
frame = clip.box(XS[6] - XS[1] + 2.3, 1.35, None, BLUE, 0.03, x=(XS[1] + XS[6]) / 2, y=Y2, z=Z_ROW, radius=0.14)
frame.show(t + 0.7)
name(Y2, "A's snapshot", "taken at its first statement", t + 0.2, BLUE)
clip.sfx(t + 0.1, "whoosh")
snap = {}
for k, i in enumerate((1, 2, 3, 6)):
    g = snap[i] = line.make(i, y=Y1)
    g.fade(t + 0.1 + 0.06 * k, 1.0, 0.1)
    g.move(t + 0.1 + 0.06 * k, y=Y2, dur=0.6, ease="inout")
sa.result(t + 0.9, "2 rows")
for k, i in enumerate((2, 3)):
    line.record_lock(i).show(t + 1.7 + 0.2 * k)
    LockTag(clip, "A", "xmax = 751", XS[i], Y1 - 0.82, size=0.2).pop(t + 1.85 + 0.2 * k)

# B is not held up
four = line.make(4, y=Y1 + 0.0, x=XS[6] + 1.8)
four.obj.location.x = XS[4]
four.pop(r + 0.1)
clip.outline(1.5, 0.95, WHITE, 0.03, x=XS[4], y=Y1, z=Z_FX, radius=0.1).pop(r + 0.2, sfx=None).fade(r + 1.2, 0.0, 0.4)
sb.result(r + 0.5, "at once", WHITE)
B.set_state(sc.t_done + 0.1, "committed")

# A looks through the snapshot
for k, i in enumerate((2, 3)):
    f = clip.rect(1.5, 0.95, BLUE, x=XS[i], y=Y2, z=Z_TEXT + 0.3, radius=0.1)
    f.fade(q + 0.1 + 0.25 * k, 0.1, 0.2)
hole = clip.outline(1.5, 0.95, DIM, 0.025, x=XS[4], y=Y2, z=Z_PANEL, radius=0.1)
hole.show(q + 0.6)
h1 = clip.text("id 4", XS[4], Y2 + 0.16, 0.24, DIM, "center", "bold")
h2 = clip.text("not visible", XS[4], Y2 - 0.2, 0.18, MUTED, "center")
h1.show(q + 0.6)
h2.show(q + 0.7)
s2.result(q + 0.8, "2 rows")

clip.finish(hold=2.4)
