"""12 · Two ways to checkpoint: PostgreSQL's is a scheduled event, InnoDB's follows the oldest dirty page all the time.

Article: the table in "Checkpoints" (when, what it writes, what it records).
"""
from animkit import *
from logview import *

clip = Clip("12_two_checkpoints", "scheduled or continuous", number=12)
N, W, STEP, T0 = 16, 0.85, 0.52, 0.9


def lane(y, name, note):
    s = LogStrip(clip, -7.2, y, 14.4, numbers=False, axis=False, h=0.5)
    clip.text(name, -7.18, y + 1.3, 0.28, WHITE, weight="bold").show(0.2)
    n = clip.text(note, 7.18, y + 1.3, 0.21, MUTED, "right")
    n.show(0.3)
    s.show(0.25)
    s.ckpt_mark(0.5, word="checkpoint")
    s.chips = {}
    l = clip.text("pages", -7.12, y + 0.72, 0.18, MUTED)
    l.show(0.4)
    for i in range(1, N + 1):
        t = T0 + STEP * (i - 1)
        r = s.add(i, "", w=W, t=t, color=GREEN)
        c = clip.rect(0.36, 0.42, RED, x=r["x"], y=y + 0.72, z=Z_FX, radius=0.06)
        c.pop(t + 0.15, sfx=None)
        s.chips[i] = c
    return s


pg = lane(1.75, "PostgreSQL", "every 5 minutes or 1 GB of WAL, by default")
my = lane(-1.55, "MySQL (InnoDB)", "all the time: page cleaners, oldest change first")


def written(s, i, t):
    s.chips[i].tint(t, GREEN, 0.15).scale(t + 0.0, 0.8, 0.12)
    clip.sfx(t, "tick")


def advance(s, i, t, dur):
    s.ckpt.move(t, x=s.pos[i], dur=dur, ease="inout")


# InnoDB: the mark trails the log by a few records
LAG = 4
for i in range(1, N - LAG + 1):
    t = T0 + STEP * (i + LAG - 1) + 0.12
    written(my, i, t)
    advance(my, i, t + 0.1, 0.28)
    my.dim(t + 0.15, i, 0.2)

# PostgreSQL: starts after record 8; its pages are written while the log keeps growing
R = 8
ts = T0 + STEP * (R - 1) + 0.45
redo = clip.rect(0.045, 1.45, WHITE, x=pg.pos[R], y=pg.y + 0.3, z=Z_ARROW)
redo.show(ts, 0.2)
rl = clip.text("redo pointer", pg.pos[R], pg.y + 1.3, 0.2, WHITE, "center", "bold", z=Z_FX)
rl.rise(ts, 0.1, 0.3, sfx="note")
for i in range(1, R + 1):
    written(pg, i, ts + 0.35 + 0.26 * i)
tj = ts + 0.35 + 0.26 * R + 0.45
clip.sfx(tj, "whoosh")
advance(pg, R, tj, 0.6)
for i in range(1, R + 1):
    pg.dim(tj + 0.3, i)
redo.fade(tj + 0.5, 0.0, 0.2)
rl.fade(tj + 0.5, 0.0, 0.2)

clip.steps([
    (0.6, "the log grows, and the changed pages stay dirty in memory"),
    (2.75, "InnoDB keeps writing the oldest one, and the checkpoint follows"),
    (ts - 0.1, "PostgreSQL notes the end of the log, then writes the dirty pages"),
    (tj - 0.1, "when all of them are on disk, its checkpoint jumps forward"),
    (tj + 2.1, "after a crash, recovery starts at the blue mark"),
])
for x, col, body in ((-2.55, RED, "dirty, only in memory"), (0.75, GREEN, "written to disk")):
    clip.rect(0.2, 0.23, col, x=x, y=-3.25, z=Z_TEXT, radius=0.04).show(0.6)
    clip.text(body, x + 0.22, -3.25, 0.2, MUTED).show(0.6)
te = tj + 2.3
for s, k in ((pg, R), (my, N - LAG)):
    b = clip.bracket(s.pos[k] + 0.06, s.pos[N] - 0.04, s.y - 0.62, "to replay", GREEN, up=False, size=0.2)
    b.show(te)
clip.sfx(te, "note")
clip.finish(hold=2.0)
