"""06 · InnoDB's only rule is about the row: at most about half a page. 5 kB, too
big for a PostgreSQL tuple, is fine; with 200 kB the longest column goes off page.

Article: "Half a page".
Scale: 0.8 units = 1 kB for the 5 kB row and the leaf page (200 kB is not to scale).
"""
from bigvalue import *

clip = Clip("06_innodb_half_page", "InnoDB: too big is half a page", number=6)
K = 0.8
X0 = -7.0
LIM, PGL = X0 + 8.0 * K, X0 + 2.032 * K
HDR = 0.36
LH, PY = 1.35, 0.35
TY = 1.7
lane_y = lambda i: PY - LH * (i + 0.5)

b = clip.box(8.0 * K + 0.2, 2 * LH + 0.2, PANEL, LINE, 0.03, x=X0 + 4.0 * K, y=PY - LH, radius=0.08)
b.show(0.2)
clip.sfx(0.2, "appear")
clip.text("leaf page", X0 - 0.08, PY + 0.38, 0.28, WHITE, weight="bold").rise(0.2)
clip.text("clustered index, 16 kB", X0 + 1.2, PY + 0.38, 0.22, MUTED).rise(0.25)
half = []
for i in range(2):
    r = clip.rect(8.0 * K, LH - 0.1, PANEL_HI, x=X0, y=lane_y(i), z=Z_PANEL + 0.1, anchor="left", radius=0.04)
    r.fade(0.5 + 0.3 * i, 1.0, 0.25)
    q = clip.text("half a page: one row at most this long", X0 + 4.0 * K, lane_y(i), 0.24, DIM, "center")
    q.show(0.6 + 0.3 * i)
    clip.sfx(0.5 + 0.3 * i, "tick")
    half.append(q)
ln = clip.line((LIM, 2.65), (LIM, PY - 2 * LH - 0.1), RED, 0.035)
ln.draw(1.3, 0.6)
clip.note(1.6, "about 8,000 bytes per row", LIM + 0.2, 2.62, 0.26, RED, weight="bold")

clip.steps([
    (0.4, "a leaf page has to hold at least two rows"),
    (2.8, "5 kB of notes: over the line in PostgreSQL…"),
    (5.0, "…but under half a page here, so it stays as it is"),
    (7.1, "200 kB can't stay: the longest column moves off page"),
    (9.3, "the record keeps a 20-byte pointer, and the row fits"),
])


def row(t, cap, txt, w):
    c = clip.text(cap, X0, TY + 0.58, 0.25, WHITE, weight="bold"); c.rise(t)
    h = Block(clip, X0, TY, HDR, 0.6, MUTED)
    v = Block(clip, X0 + HDR, TY, 0.2, 0.6, GREEN, txt, 0.26)
    h.show(t, 0.2); v.show(t + 0.05, 0.2)
    v.resize(t + 0.15, w, None, 0.6)
    clip.sfx(t + 0.15, "whoosh")
    return c, h, v


# 5 kB
c, h, v = row(2.8, "id 2, notes: 5 kB", "5 kB", 5 * K)
pl = clip.line((PGL, TY + 0.42), (PGL, TY - 0.42), WHITE, 0.035)
pl.draw(3.4, 0.25)
pn = clip.text("PostgreSQL's line, about 2 kB", PGL + 0.0, TY - 0.6, 0.22, WHITE); pn.rise(3.5)
bad = clip.pill("too big for a PostgreSQL tuple", LIM + 0.2, TY, 0.24, RED, BG, align="left")
bad.pop(3.9, sfx="error")
for q in (bad, pl, pn):
    q.fade(5.0, 0.0, 0.25)
c.fade(5.3, 0.0, 0.3)
half[0].fade(5.3, 0.0, 0.2)
for q in (h, v):
    q.move(5.3, y=lane_y(0), dur=0.6)
ok = clip.pill("fits", LIM + 0.2, lane_y(0), 0.24, GREEN, BG, align="left")
ok.pop(5.9, sfx="confirm")

# 200 kB
c, h, v = row(7.1, "another row, notes: 200 kB (not to scale)", "200 kB", 7.0 - X0 - HDR)
v.tint(7.9, RED, 0.2)
clip.sfx(7.95, "error")
ok.fade(8.4, 0.0, 0.25)
OX, OW = 1.2, 5.8
bx = clip.box(OW, 2 * LH + 0.2, PANEL, LINE, 0.03, x=OX + OW / 2, y=PY - LH, radius=0.08)
bx.show(0.35)
bx.kids[1].tint(8.6, WHITE, 0.3)
clip.text("overflow pages", OX, PY + 0.38, 0.28, WHITE, weight="bold").rise(0.35)
v.move(8.7, x=OX + 0.25, y=PY - LH, dur=0.7)
v.resize(8.7, OW - 0.5, 1.6, 0.7)
clip.sfx(8.7, "whoosh")
v.tint(9.3, GREEN, 0.3)
p = Block(clip, X0 + HDR, TY, 0.3, 0.6, BLUE); p.show(8.8, 0.2)
c.fade(9.6, 0.0, 0.3)
half[1].fade(9.6, 0.0, 0.2)
for q in (h, p):
    q.move(9.6, y=lane_y(1), dur=0.6)
clip.note(10.3, "20-byte pointer", X0 + HDR + 0.5, lane_y(1), 0.26, BLUE)
a = clip.arrow((X0 + 2.95, lane_y(1)), (OX + 0.2, lane_y(1) + 0.35), (2.0, 0), (-1.4, 0), color=BLUE, width=0.05, head=0.18)
a.draw(10.6, 0.5)
clip.finish(hold=2.2)
