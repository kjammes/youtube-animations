"""03 · PostgreSQL writes the row lock into the tuple: xmax = 751. A million
locks are a million tuple writes, and no lock table.

Article: "PostgreSQL: the lock is in the row" (xmax, "lock only", no limit on
locked rows).
"""
from lockview import *

clip = Clip("03_pg_lock_in_the_row", "PostgreSQL: the lock is in the row", number=3)
A = Strip(clip, "A", 3.2).show(0.15)
cols = [("xmin", 5, "right"), ("xmax", 5, "right"), ("t_ctid", 7, "left"), ("id", 3, "right"), ("owner", 12, "left"),
        ("balance", 8, "right")]
T = Table(clip, -5.6, 1.45, cols, capacity=1, size=fit(clip, cols, 11.2, 0.22), row_h=1.0, pad=0.22,
          title="heap tuple (0,2)")
T.add(2, [750, 0, "(0,2)", 2, "invincible", 200])
T.show(0.3)

sa = A.run(0.7, "SELECT * FROM accounts WHERE id = 2 FOR UPDATE")
t = sa.t_done + 0.2
T2 = t + 4.4
clip.steps([
    (t, "A locks the row: its transaction ID goes into xmax"),
    (t + 2.0, "no new tuple: a \"lock only\" bit sits next to xmax"),
    (T2, "and a statement that locks a million rows?"),
    (T2 + 1.7, "it writes to a million tuples, no table of locks fills up"),
    (T2 + 4.0, "no limit on locks, but each is a write: page dirtied, logged"),
])

# the lock lands in xmax
TY = -1.55
c = T.cell(2, "xmax")
hl = ring(clip, T, 2, "xmax", GREEN)
T.set(t + 0.25, 2, "xmax", 751, GREEN)
hl.pop(t + 0.35, sfx="mark")
tag = LockTag(clip, "A", "row lock", c[0], TY, size=0.32)
tag.pop(t + 0.75, sfx="confirm")
up = clip.line((c[0], TY + 0.33), (c[0], c[1] - 0.45), GREEN, 0.03)
up.draw(t + 0.75, 0.3)
bit = clip.pill("lock only", tag.g.x + tag.w / 2 + 0.25, TY, 0.28, PANEL_HI, GREEN, align="left")
bit.pop(t + 2.1)
clip_note = clip.note(t + 2.5, "SELECT ... FOR UPDATE writes this", bit.x + bit.w / 2 + 0.25, TY, 0.24, MUTED)

# a million of them
for i in (T.g, hl, tag.g, up, bit, clip_note):
    i.fade(T2 - 0.25, 0.0, 0.3)
A.run(T2, "SELECT * FROM accounts FOR UPDATE")
NX, NY = 34, 9
GX, GY, DX, DY = -7.15, 1.75, 0.262, 0.42
sw0, sw1 = T2 + 1.5, T2 + 4.2
for r in range(NY):
    for q in range(NX):
        cell = clip.rect(0.2, 0.26, LINE, x=GX + q * DX, y=GY - r * DY, z=Z_PANEL, radius=0.04)
        cell.fade(T2 + 0.1 + 0.012 * q, 1.0, 0.25)
        k = (r * NX + q) / (NX * NY)
        cell.tint(sw0 + (sw1 - sw0) * k, GREEN, 0.12)
        if q % 17 == 0:
            clip.sfx(sw0 + (sw1 - sw0) * k, "tick", 0.7)
px = 2.6
l1 = clip.text("tuples written", px, 1.75, 0.26, MUTED, weight="medium")
l1.rise(T2 + 0.6)
n = clip.text("0", px, 1.1, 0.62, WHITE, weight="bold")
n.rise(T2 + 0.6)
for i in range(1, 11):
    n = n.swap(sw0 + (sw1 - sw0) * i / 10 - 0.2, "{:,}".format(100000 * i), GREEN if i == 10 else WHITE, dur=0.2,
               sfx=None)
l2 = clip.text("entries in a table of row locks", px, -0.05, 0.26, MUTED, weight="medium")
l2.rise(T2 + 0.8)
z = clip.text("0", px, -0.7, 0.62, WHITE, weight="bold")
z.rise(T2 + 0.8)
none = clip.text("there is no such table", px, -1.35, 0.23, MUTED)
none.rise(T2 + 1.9)
w = clip.pill("a row lock is a write", 0.0, -2.85, 0.26, WHITE, BG)
w.pop(T2 + 4.3, sfx="confirm")

clip.finish(hold=2.2)
