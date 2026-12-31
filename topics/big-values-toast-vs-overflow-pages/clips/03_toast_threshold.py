"""03 · When a tuple counts as too big: the 2,032-byte line, a quarter of a
page. Text is compressed and stays; packed data moves out and leaves a pointer.

Article: "When a tuple counts as too big".
Scale: 2 units = 1 kB for the tuple, the heap page lanes and the toast page.
"""
from bigvalue import *

clip = Clip("03_toast_threshold", "PostgreSQL: too big is a quarter of a page", number=3)
K = 2.0
X0 = -7.0
LIM = X0 + 2.032 * K
HDR = 0.3                                    # id, owner, balance (drawn a little wider than to scale)
LH, PY = 0.74, 0.5                          # lane height, top of the pages
TX = 2.3                                     # left edge of the toast page


def page(x, title, note, t):
    g = clip.box(2.032 * K + 0.2, 4 * LH + 0.2, PANEL, LINE, 0.03, x=x + 1.016 * K, y=PY - 2 * LH, radius=0.08)
    g.show(t)
    clip.text(title, x - 0.08, PY + 0.38, 0.28, WHITE, weight="bold").rise(t)
    clip.text(note, x - 0.08 + clip.text_w(title + "  ", 0.28), PY + 0.38, 0.22, MUTED).rise(t + 0.05)
    lanes = []
    for i in range(4):
        r = clip.rect(2.032 * K, LH - 0.1, PANEL_HI, x=x, y=PY - LH * (i + 0.5), z=Z_PANEL + 0.1, anchor="left", radius=0.04)
        r.fade(t + 0.25 + 0.18 * i, 1.0, 0.25)
        lanes.append(r)
    return lanes


lane_y = lambda i: PY - LH * (i + 0.5)
page(X0, "heap page 0", "8 kB", 0.2)
page(TX, "toast table", "8 kB pages", 0.4)
clip.sfx(0.2, "appear")
quarter = []
for i in range(4):
    q = clip.text("a quarter of the page", X0 + 1.016 * K, lane_y(i), 0.22, DIM, "center")
    q.show(0.5 + 0.18 * i)
    clip.sfx(0.45 + 0.18 * i, "tick")
    quarter.append(q)
ln = clip.line((LIM, 2.75), (LIM, PY - 4 * LH - 0.1), RED, 0.035)
ln.draw(1.3, 0.6)
clip.note(1.6, "2,032 bytes per tuple", LIM + 0.2, 2.72, 0.26, RED, weight="bold")

clip.steps([
    (0.4, "a page should hold at least four tuples, so the line is a quarter"),
    (3.0, "5 kB of text puts the tuple over the line"),
    (4.6, "first try: compress it. 1.7 kB, so it stays in the tuple"),
    (7.2, "packed data, such as an image, does not get smaller"),
    (9.4, "so it is cut up and moved out of line. A pointer stays"),
])
TY = 1.75


def tuple_in(t, label, body):
    cap = clip.text(label, X0, TY + 0.6, 0.25, WHITE, weight="bold")
    cap.rise(t)
    h = Block(clip, X0, TY, HDR, 0.5, MUTED)
    v = Block(clip, X0 + HDR, TY, 0.3, 0.5, GREEN, body, 0.24)
    h.show(t, 0.2); v.show(t + 0.05, 0.2)
    v.resize(t + 0.15, 5 * K, None, 0.7)
    clip.sfx(t + 0.15, "whoosh")
    return cap, h, v


# 1. text: compress and keep
cap, h, v = tuple_in(3.0, "id 2, notes: text", "5 kB")
over = clip.pill("over the line", 5.2, TY, 0.24, RED, BG)
over.pop(3.95, sfx="error")
over.fade(4.6, 0.0, 0.2)
v.tint(3.9, RED, 0.15).tint(4.7, GREEN, 0.4)
v.resize(4.8, 1.667 * K, None, 0.7)
v.relabel(5.1, "1.7 kB")
clip.sfx(4.8, "whoosh")
z = clip.note(5.2, "compressed with pglz, the default", LIM + 0.2, TY, 0.24, MUTED)
quarter[0].fade(6.0, 0.0, 0.2)
for b in (h, v):
    b.move(6.0, y=lane_y(0), dur=0.6)
ok = clip.pill("fits", LIM + 0.55, lane_y(0), 0.22, GREEN, BG)
ok.pop(6.5, sfx="confirm")
z.fade(6.8, 0.0, 0.25); cap.fade(6.3, 0.0, 0.25)

# 2. packed: compression does not help, move out
cap, h, v = tuple_in(7.1, "id 2, notes: already compressed", "5 kB")
v.tint(8.0, RED, 0.15)
v.resize(8.15, 4.75 * K, None, 0.25)
v.resize(8.4, 5 * K, None, 0.3)
clip.sfx(8.15, "tick")
nz = clip.pill("no space saved", 5.2, TY + 0.6, 0.24, RED, BG)
nz.pop(8.45, sfx="error")
nz.fade(9.4, 0.0, 0.2)
v.hide(9.6, 0.05)
x = X0 + HDR
for i, (kb, txt) in enumerate(((1.996, "1,996 B"), (1.996, "1,996 B"), (1.008, "1,008 B"))):
    c = Block(clip, x, TY, kb * K, 0.5, RED, txt, 0.22, z=Z_ROW + 0.1 + 0.02 * i)
    c.show(9.58, 0.05)
    c.move(9.9 + 0.2 * i, x=TX, y=lane_y(i), dur=0.6)
    c.tint(10.4 + 0.2 * i, GREEN, 0.3)
    clip.sfx(9.9 + 0.2 * i, "whoosh" if i == 0 else "tick")
    x += kb * K
p = Block(clip, X0 + HDR, TY, 0.26, 0.5, BLUE)
p.show(10.0, 0.2)
quarter[1].fade(10.7, 0.0, 0.2)
for b in (h, p):
    b.move(10.7, y=lane_y(1), dur=0.6)
cap.fade(10.7, 0.0, 0.3)
a = clip.arrow((X0 + 3.1, lane_y(1)), (TX - 0.16, lane_y(0)), (2.0, 0), (-2.0, 0), color=BLUE, width=0.045, head=0.17)
a.draw(11.6, 0.5)
clip.note(11.35, "pointer, about 18 bytes", X0 + HDR + 0.42, lane_y(1), 0.24, BLUE)
clip.finish(hold=2.0)
