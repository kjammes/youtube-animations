"""01 · Two transactions want one row: shared locks stack, an exclusive lock
makes everyone else wait until its transaction ends.

Article: "What a lock is, and who it blocks" (the two modes, strict two-phase
locking).
"""
from lockview import *

clip = Clip("01_two_transactions_one_row", "two transactions, one row", number=1)

# the row
row = Table(clip, -3.0, 2.55, [("id", 3, "left"), ("owner", 13, "left"), ("balance", 8, "right")], capacity=1, size=0.46,
            row_h=0.8, title="accounts")
row.g.obj.location.x = -row.W / 2
row.x0 = -row.W / 2
row.add(2, [2, "invincible", 200])
row.show(0.15)
TY = 0.42
LOW = 1.35                     # the row starts in the middle and moves up for the second act
row.g.obj.location.y = row.y0 - LOW

T2 = 4.6                       # the second act starts here
clip.steps([
    (0.8, "shared lock: I am reading this, it has to stay as it is"),
    (2.3, "any number of transactions can hold one together"),
    (T2, "exclusive lock: I am changing this"),
    (T2 + 1.7, "nobody else can hold any lock on the row, so B waits"),
    (T2 + 3.5, "the statement is done, but A keeps the lock until it commits"),
    (T2 + 5.4, "A's transaction ends, the lock is released, B goes on"),
])

# 1. shared locks stack
tags = []
for i, who in enumerate("ABC"):
    tags.append(LockTag(clip, who, "shared", -2.4 + 2.4 * i, TY - LOW, size=0.28))
    tags[-1].pop([1.0, 2.0, 2.6][i])
many = clip.pill("no conflict", 0.0, TY - LOW - 0.75, 0.24, GREEN, BG)
many.pop(3.1, sfx="confirm")
for tg in tags:
    tg.release(T2 - 0.5)
many.fade(T2 - 0.45, 0.0, 0.3)
row.g.move(T2 - 0.35, y=row.y0, dur=0.6, ease="inout")
clip.sfx(T2 - 0.35, "whoosh")

# 2. the exclusive lock over time: x runs with the clock
X0, RATE = -4.9, 1.78


def at(t):
    return X0 + (t - T2) * RATE


tracks = {"A": -0.95, "B": -2.5}
for who, y in tracks.items():
    b = badge(clip, who, -7.05, y, 0.22)
    n = clip.text("session " + who, -6.7, y, 0.23, WHITE, weight="medium")
    ln = clip.bar(7.2 - X0, 0.025, LINE, x=X0, y=y, z=Z_PANEL)
    for i in (b, n, ln):
        i.show(T2 - 0.1)


def event(t, who, body):
    y = tracks[who]
    d = clip.disc(0.09, WHITE, x=at(t), y=y, z=Z_FX + 0.1)
    d.pop(t, sfx="tick")
    l = clip.text(body, at(t), y + 0.45, 0.22, WHITE, "center", "bold")
    l.rise(t, 0.1, 0.3)


def grow(who, t0, t1, color):
    r = clip.rect((t1 - t0) * RATE, 0.4, color, x=at(t0), y=tracks[who], z=Z_ROW, anchor="left")
    r.set_scale_now(0.001, 1.0)
    r.fade(t0, 1.0, 0.0)
    r.scale_x(t0, 1.0, t1 - t0, "linear")
    return r


tU, tS, tB, tC = T2 + 0.7, T2 + 1.35, T2 + 2.0, T2 + 5.5
tEnd = tC + 1.25
event(T2 + 0.1, "A", "BEGIN")
event(tU, "A", "UPDATE")
grow("A", tU, tC, GREEN)
clip.text("holds the exclusive lock", at((tU + tC) / 2), tracks["A"], 0.24, BG, "center", "bold", z=Z_TEXT).show(tU + 3.4)
event(tC, "A", "COMMIT")
event(tB, "B", "UPDATE")
grow("B", tB, tC, AMBER)
clip.text("waits", at((tB + tC) / 2), tracks["B"], 0.24, BG, "center", "bold", z=Z_TEXT).show(tB + 2.3)
grow("B", tC, tEnd, GREEN)
clip.text("holds it", at((tC + tEnd) / 2), tracks["B"], 0.24, BG, "center", "bold", z=Z_TEXT).show(tEnd - 0.2)

a = LockTag(clip, "A", "exclusive", -0.2, TY, size=0.26, align="right").pop(tU)
b = LockTag(clip, "B", "exclusive", 0.2, TY, WAIT, size=0.26, align="left").pop(tB, wait_until=tC)
row.set(tU + 0.2, 2, "balance", 150, WHITE)
changed(tU + 0.2, row, 2)

# the statement is over long before the lock is
se = clip.line((at(tS), tracks["A"] - 0.24), (at(tS), tracks["A"] - 0.55), MUTED, 0.02)
se.draw(T2 + 3.6, 0.2)
clip.note(T2 + 3.7, "statement ends here, the lock does not", at(tS) + 0.12, tracks["A"] - 0.5, 0.19, MUTED)

a.release(tC)
b.grant(tC + 0.15)
b.g.move(tC + 0.35, x=0.0, dur=0.45, ease="inout")

clip.finish(end=tEnd + 2.0)
