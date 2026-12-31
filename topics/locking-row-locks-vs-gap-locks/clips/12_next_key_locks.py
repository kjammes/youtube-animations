"""12 · InnoDB stops the insert: next-key locks on 2, 3 and 6 close the gaps, so
B's insert intention lock waits.

Article: "Ranges and gaps" (InnoDB, REPEATABLE READ).
"""
from lockview import *

clip = Clip("12_next_key_locks", "InnoDB stops the insert", number=12)
level(clip, 0.2, "InnoDB, REPEATABLE READ")
A = Lane(clip, "A", -7.4, slots=4).show(0.15)
B = Lane(clip, "B", 0.2, slots=4).show(0.25)
LY = -1.55
line = IndexLine(clip, LY)
line.show(0.35)

sa = A.run(0.8, 0, RANGE, inline=True)
t = sa.t_done + 0.1
sb = B.run(t + 2.4, 1, INS4, inline=True)
r = sb.t_done + 0.1
s2 = A.run(r + 1.7, 2, RANGE, inline=True)
q = s2.t_done + 0.1
tC = q + 1.5
clip.steps([
    (t - 0.4, "the scan takes a next-key lock on every record it passes"),
    (t + 1.4, "record 6 too, the first past the range: gap (3, 6) is closed"),
    (r, "B asks for an insert intention lock on that gap, and waits"),
    (q - 0.4, "A reads again: still two rows, nothing could be inserted"),
    (tC + 0.1, "A commits: its locks go, and B's insert goes through"),
])

# the scan
spans = []
br = clip.bracket(LINE_X[2] - 0.8, LINE_X[4] + (LINE_X[6] - LINE_X[4]) / 2, LY - 0.72, "id BETWEEN 2 AND 5", WHITE,
                  up=False, size=0.21)
br.show(t - 0.2)
for k, (a, b) in enumerate(((1, 2), (2, 3), (3, 6))):
    tk = t + 0.2 + (0.45 * k if k < 2 else 1.4)
    clip.sfx(tk, "tick")
    sp = line.next_key(a, b).show(tk, 0.4)
    pk = padlock(clip, LINE_X[b] + 0.55, LY + 0.24, 0.2)
    pk.pop(tk + 0.2, sfx=None)
    spans.append((sp, pk))
sa.result(t + 0.9, "2 rows")
name = clip.note(t + 1.9, "next-key lock on 6: the gap and the record", LINE_X[6] + 0.8, LY - 1.1, 0.21, HELD, "right")
name.fade(r + 0.4, 0.0, 0.3)

# B's insert meets the gap lock
hy = LY + 1.35
four = line.make(4, y=hy, stroke=WAIT)
four.pop(r)
four.move(r + 0.5, y=LY + 1.05, dur=0.2, ease="in")
four.move(r + 0.7, y=hy, dur=0.4, ease="out")
clip.sfx(r + 0.7, "error")
gapsp = spans[2][0]
gapsp.fill.fade(r + 0.7, 0.24, 0.12)
gapsp.fill.fade(r + 0.95, 0.09, 0.4)
sb.wait(r + 0.7, tC + 0.5, body="waits")
want = LockTag(clip, "B", "insert intention", LINE_X[4] + 0.95, hy, WAIT, size=0.23, align="left")
want.pop(r + 0.9, wait_until=tC + 0.3)

# A reads again
for k, i in enumerate((2, 3)):
    f = clip.rect(1.5, 0.95, WHITE, x=LINE_X[i], y=LY, z=Z_TEXT + 0.3, radius=0.1)
    f.fade(q + 0.1 + 0.2 * k, 0.12, 0.15)
    f.fade(q + 0.5 + 0.2 * k, 0.0, 0.4)
s2.result(q + 0.5, "2 rows")

# commit
A.run(tC - 0.2, 3, "COMMIT")
A.set_state(tC + 0.15, "committed")
clip.sfx(tC + 0.15, "vanish")
for sp, pk in spans:
    sp.hide(tC + 0.15)
    pk.unlock(tC + 0.15)
want.grant(tC + 0.45)
four.kids[1].tint(tC + 0.45, HELD, 0.25)
line.labels[2].fade(tC + 0.8, 0.0, 0.2)
four.move(tC + 0.85, y=LY, dur=0.5, ease="out")
clip.sfx(tC + 0.85, "whoosh")
want.g.fade(tC + 0.95, 0.0, 0.3)
four.kids[1].tint(tC + 1.5, LINE, 0.4)
sb.result(tC + 1.0, "inserted")

p = clip.pill("no phantom for A, a wait for B", 0.0, -3.1, 0.24, WHITE, BG)
p.pop(q + 0.9)

clip.finish(hold=1.7)
