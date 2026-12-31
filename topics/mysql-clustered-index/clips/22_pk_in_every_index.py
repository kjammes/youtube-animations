"""22 · The primary key is stored in every secondary index entry: idx_owner
with an INT key and with a CHAR(36) UUID key, 278 against 686 leaf pages.

Article: "Every other index goes through the primary key".
"""
from cindex import *

clip = Clip("22_pk_in_every_index", "a long key makes every index bigger", number=22)
UU = ["3b9f1c52-7d0e-4a86-9c41-e25d8f60ab17", "c07e4d19-52ab-4f3e-8b6d-91f3a2c85e04", "71a8e6f3-0c94-4d2b-a57f-6e10b9d43c28"]
OW = ["atom eve", "invincible", "omni-man"]
LXX, RXX, Y = -7.0, -1.35, 1.75
size = 0.33
A = Table(clip, LXX, Y, [("owner", 12, "left"), ("id", 3, "right")], capacity=3, size=size, row_h=0.5, pad=0.24, title="idx_owner", name="A")
B = Table(clip, RXX, Y, [("owner", 12, "left"), ("id", 36, "left")], capacity=3, size=size, row_h=0.5, pad=0.24, title="idx_owner", name="B")
for x, s, t in ((LXX, "id INT PRIMARY KEY", 0.2), (RXX, "id CHAR(36) PRIMARY KEY", 0.4)):
    clip.text(s, x + 0.02, Y + 0.95, 0.3, WHITE, weight="bold").rise(t)
for T_, ids in ((A, [1, 2, 3]), (B, UU)):
    for o, i in zip(OW, ids):
        T_.add(o, [o, i])
A.show(0.4); B.show(0.6)
clip.steps([
    (0.5, "the same index, on two tables"),
    (2.2, "every entry repeats the row's primary key"),
    (4.3, "200,000 rows in each: count idx_owner's leaf pages"),
    (8.1, "same rows, same index, about 2.5 times the size"),
])
for j, o in enumerate(OW):
    for T_ in (A, B):
        c = T_.cols[1]
        h = clip.rect(c["w"] - 0.12, T_.row_h * 0.8, RED, x=T_.x0 + c["x"] + c["w"] / 2, y=T_.y0 + T_.slot_y(j), z=Z_ROW + 0.1, radius=0.05)
        h.fade(2.4 + 0.15 * j, 0.09, 0.2)
        h.fade(7.9, 0.05, 0.4)
    clip.sfx(2.4 + 0.15 * j, "tick")
clip.note(2.9, "a number", A.x0 + A.W, Y - A.H - 0.3, 0.24, RED, "right").hide(4.2, 0.2)
clip.note(3.1, "36 characters", B.x0 + B.cols[1]["x"] + 0.24, Y - B.H - 0.3, 0.24, RED).hide(4.2, 0.2)

# one block = 14 leaf pages
BW, BH, BG_ = 0.36, 0.3, 0.07
def blocks(x0, n, cols, t0, t1, color):
    for i in range(n):
        r = clip.rect(BW, BH, color, x=x0 + BW / 2 + (i % cols) * (BW + BG_), y=-1.25 - (i // cols) * (BH + BG_), z=Z_PANEL, radius=0.04)
        ti = t0 + (t1 - t0) * i / 49
        r.fade(ti, 0.8, 0.15)
        if i % 2 == 0:
            clip.sfx(ti, "tick", 0.7)
t0, t1 = 4.7, 7.4
blocks(LXX, 20, 7, t0, t1, GREEN)
blocks(RXX, 49, 13, t0, t1, RED)
def count(x, y, n, col, t_end, al):
    s = clip.text("0", x, y, 0.6, WHITE, al, "heavy"); s.show(t0, 0.1)
    K = 4 if al == "left" and n < 400 else 9
    for k in range(1, K + 1):
        s = s.swap(t0 + 0.15 + (t_end - t0) * (k - 1) / K, str(round(n * k / K)), col if k == K else WHITE, dur=0.2, sfx=None)
yb = -3.05
tA = t0 + (t1 - t0) * 20 / 49
count(LXX, yb, 278, GREEN, tA, "left")
count(RXX, yb, 686, RED, t1, "left")
for x in (LXX, RXX):
    clip.text("leaf pages", x + 3.6 * clip.ADV * 0.6 + 0.05, yb - 0.08, 0.27, WHITE, weight="medium").rise(t0 + 0.1)
clip.note(5.2, "1 block ≈ 14 leaf pages", 7.2, yb - 0.08, 0.2, MUTED, "right")
clip.finish(end=11.2)
