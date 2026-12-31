"""11 · A phantom: A locks the rows it finds, B inserts id 4 into the range, and
A's second read has three rows.

Article: "Ranges and gaps" (READ COMMITTED, both databases).
"""
from lockview import *

clip = Clip("11_phantom", "a phantom row", number=11)
level(clip, 0.2, "PostgreSQL and InnoDB, READ COMMITTED")
A = Lane(clip, "A", -7.4, slots=4).show(0.15)
B = Lane(clip, "B", 0.2, slots=4).show(0.25)
LY = -0.55
line = IndexLine(clip, LY)
line.show(0.35)

sa = A.run(0.8, 0, RANGE, inline=True)
t = sa.t_done + 0.1
sb = B.run(t + 2.3, 1, INS4, inline=True)
r = sb.t_done + 0.1
tC = r + 1.4
sc = B.run(tC, 2, "COMMIT")
s2 = A.run(tC + 0.9, 3, RANGE, inline=True)
q = s2.t_done + 0.1
clip.steps([
    (t - 0.7, "A locks the range from 2 to 5 and finds two rows"),
    (t + 1.6, "only records 2 and 3 are locked, the gap stays open"),
    (r - 0.2, "B inserts id 4 into the range: nothing to wait for"),
    (tC + 0.6, "A runs the same query again, in the same transaction"),
    (q + 0.2, "three rows: id 4 is a phantom"),
])

# the range, and the locks on what was found
x5 = LINE_X[4] + (LINE_X[6] - LINE_X[4]) / 2
br = clip.bracket(LINE_X[2] - 0.8, x5, LY - 0.72, "id BETWEEN 2 AND 5", WHITE, up=False, size=0.21)
br.show(t - 0.2)
for k, i in enumerate((2, 3)):
    line.record_lock(i).show(t + 0.2 + 0.2 * k)
    padlock(clip, LINE_X[i] + 0.55, LY + 0.24, 0.2).pop(t + 0.35 + 0.2 * k, sfx=None)


def read(x, name, ids, t, phantom=None):
    """The rows one read returned, copied down from the line."""
    y = -2.6
    lab = clip.text(name, x, y, 0.24, WHITE, weight="bold")
    lab.rise(t)
    for k, i in enumerate(ids):
        bad = i == phantom
        g = clip.box(1.0, 0.55, PANEL, RED if bad else LINE, 0.03, x=LINE_X[i], y=LY, z=Z_FX, radius=0.09)
        clip.text("id %d" % i, 0, 0, 0.24, RED if bad else WHITE, "center", "bold", z=0.1, parent=g)
        g.show(t + 0.1 + 0.12 * k, 0.15)
        g.move(t + 0.15 + 0.12 * k, x=x + 2.55 + 1.2 * k, y=y, dur=0.55, ease="inout")
    clip.sfx(t + 0.15, "whoosh")


read(-7.3, "first read", (2, 3), t + 0.6)
sa.result(t + 1.1, "2 rows")

# the insert
four = line.make(4, y=LY + 1.05)
four.pop(r)
four.move(r + 0.45, y=LY, dur=0.45, ease="out")
clip.sfx(r + 0.45, "whoosh")
line.labels[2].fade(r + 0.45, 0.0, 0.2)
sb.result(r + 0.9, "at once", WHITE)
B.set_state(sc.t_done + 0.1, "committed")

# the second read
s2.result(q + 1.0, "3 rows", RED)
line.record_lock(4).show(q + 0.2)
padlock(clip, LINE_X[4] + 0.55, LY + 0.24, 0.2).pop(q + 0.35, sfx=None)
read(0.3, "second read", (2, 3, 4), q + 0.5, phantom=4)
p = clip.pill("phantom", 0.3 + 2.55 + 2.4, -3.2, 0.24, RED, BG)
p.pop(q + 1.5, sfx="error")

clip.finish(hold=2.2)
