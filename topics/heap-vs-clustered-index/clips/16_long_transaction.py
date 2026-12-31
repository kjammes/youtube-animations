"""16 · Neither escapes the long transaction: it holds back VACUUM and purge.

Article: "Old versions and cleanup" ("One session left open holds back VACUUM
in PostgreSQL and purge in InnoDB, for every table"). Each tile is a row version.
"""
from animkit import *
from sideview import *

clip = Clip("16_long_transaction", "one long transaction", number=16)
TW, TH, PX, PYY = 0.76, 0.34, 0.88, 0.43
ROUNDS, COLS = 4, 8
t = 2.0                                        # updates start
CLOSE = t + 6.6

# the open session, across both halves
clip.text("one session left open", PGX, 3.3, 0.24, WHITE, weight="bold").rise(0.35)
bar = clip.bar(14.6, 0.2, RED, x=PGX, y=2.92)
bar.obj.scale.x = 0.001
bar.fade(0.5, 1.0, 0.1)
bar.scale_x(0.5, 0.92, CLOSE - 0.5, "linear")
engines(clip, 0.3, y=2.3)


def tile(x, y, color, tt=None):
    r = clip.rect(TW, TH, color, x=x, y=y, z=Z_ROW, radius=0.05)
    if tt is not None:
        r.fade(tt, 1.0, 0.15)
    return r


GX0, IX0 = PGX + TW / 2, INX + TW / 2
clip.text("heap", PGX, 1.72, 0.21, WHITE, weight="bold").show(0.5)
clip.text("PRIMARY", INX, 1.72, 0.21, WHITE, weight="bold").show(0.6)
clip.text("undo log", INX, 0.72, 0.21, WHITE, weight="bold").show(0.6)
GY, UY = 1.3, 0.3
grid = [[tile(GX0 + c * PX, GY - r * PYY, GREEN) for c in range(COLS)] for r in range(ROUNDS + 1)]
for r in range(ROUNDS + 1):                   # the empty places of both areas
    for c in range(COLS):
        clip.outline(TW, TH, LINE, 0.02, x=GX0 + c * PX, y=GY - r * PYY, z=Z_PANEL, radius=0.05).show(0.5 + 0.02 * c)
        if r < ROUNDS:
            clip.outline(TW, TH, LINE, 0.02, x=IX0 + c * PX, y=UY - r * PYY, z=Z_PANEL, radius=0.05).show(0.6 + 0.02 * c)
table = [tile(IX0 + c * PX, GY, GREEN) for c in range(COLS)]
for c in range(COLS):
    grid[0][c].fade(0.8 + 0.04 * c, 1.0, 0.2)
    table[c].fade(0.9 + 0.04 * c, 1.0, 0.2)
und = [[tile(IX0 + c * PX, UY - r * PYY, AMBER) for c in range(COLS)] for r in range(ROUNDS)]

TY = -1.95
tp = Tally(clip, PGX, [("dead tuples", 0)], y=TY, size=0.6, lsize=0.24, digits=2).show(0.8)
ti = Tally(clip, INX, [("history list length", 0)], y=TY, size=0.6, lsize=0.24, digits=2).show(0.9)

clip.steps([
    (0.7, "a transaction opens and stays open"),
    (t, "every update leaves an old version that it may still need"),
    (t + 2.4, "PostgreSQL: dead tuples pile up in the heap and in every index"),
    (t + 4.4, "InnoDB: the table stays clean, but the undo log grows"),
    (CLOSE, "the session ends, and both cleanups can go ahead"),
    (CLOSE + 2.5, "one open session holds back both, for every table"),
])

for r in range(ROUNDS):
    for c in range(COLS):
        tt = t + 0.2 + r * 1.15 + 0.1 * c
        grid[r][c].tint(tt, AMBER, 0.15)
        grid[r + 1][c].fade(tt + 0.05, 1.0, 0.15)
        table[c].tint(tt, RED, 0.08).tint(tt + 0.15, GREEN, 0.25)
        und[r][c].fade(tt + 0.05, 1.0, 0.15)
        if c % 2 == 0:
            clip.sfx(tt, "tick", 0.7)
        if c % 4 == 3:
            n = r * COLS + c + 1
            for tl in (tp, ti):
                tl.nums[0] = tl.nums[0].swap(tt, str(n), AMBER, dur=0.25, sfx=None)

b1 = clip.pill("VACUUM can't remove them yet", PGX, -2.8, 0.21, RED, BG, align="left")
b2 = clip.pill("purge has to wait", INX, -2.8, 0.21, RED, BG, align="left")
b1.pop(t + 2.9, sfx="error")
b2.pop(t + 4.9, sfx="error")

# the session ends
bar.tint(CLOSE + 0.1, GREEN, 0.3)
clip.text("closed", 7.18, 3.3, 0.24, GREEN, "right", "bold").rise(CLOSE + 0.1, sfx="confirm")
b1.hide(CLOSE + 0.3)
b2.hide(CLOSE + 0.3)
for r in range(ROUNDS):
    for c in range(COLS):
        grid[r][c].fade(CLOSE + 0.9 + 0.12 * r + 0.03 * c, 0.0, 0.25)
        und[r][c].fade(CLOSE + 1.0 + 0.12 * r + 0.03 * c, 0.0, 0.25)
clip.sfx(CLOSE + 0.9, "whoosh")
c1 = clip.pill("VACUUM", PGX, -2.8, 0.21, GREEN, BG, align="left")
c2 = clip.pill("purge", INX, -2.8, 0.21, GREEN, BG, align="left")
c1.pop(CLOSE + 0.7)
c2.pop(CLOSE + 0.8)
for tl in (tp, ti):
    tl.nums[0] = tl.nums[0].swap(CLOSE + 1.6, "0", GREEN)
clip.finish(end=CLOSE + 5.0)
