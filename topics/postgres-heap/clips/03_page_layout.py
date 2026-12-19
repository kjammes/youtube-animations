"""03 · Inside a page: a 24 B header, line pointers growing from the front,
tuples growing from the back, free space in the middle. When they meet, the
page is full.

Article: "Pages, line pointers and tuples" (the page diagram).
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("03_page_layout", "inside an 8 kB page", number=3)

PX0, PX1, PY0, PY1 = -5.6, 5.6, 2.45, -2.75     # page box
PAD = 0.22
LANES = 6
LH = (PY0 - PY1 - 2 * PAD) / LANES
def lane_y(i):
    return PY0 - PAD - LH * (i + 0.5)
BH = LH * 0.78
HDR_W, PW, TW, G = 2.2, 0.62, 3.42, 0.1

page = clip.box(PX1 - PX0, PY0 - PY1, PANEL, MUTED, 0.03, x=(PX0 + PX1) / 2, y=(PY0 + PY1) / 2, radius=0.12)
page.show(0.2, 0.5)
ttl = clip.text("page 0", PX0, PY0 + 0.38, 0.3, WHITE, weight="bold")
ttl2 = clip.text("8 kB", PX0 + 7 * clip.ADV * 0.3, PY0 + 0.38, 0.24, MUTED, weight="medium")
ttl.rise(0.3); ttl2.rise(0.35)

hdr = clip.box(HDR_W, BH, PANEL_HI, MUTED, 0.025, x=PX0 + PAD + HDR_W / 2, y=lane_y(0), z=Z_TEXT, radius=0.06)
clip.text("header", 0, 0.1, 0.22, WHITE, "center", "bold", z=0.1, parent=hdr)
clip.text("24 B", 0, -0.2, 0.17, MUTED, "center", "medium", z=0.1, parent=hdr)
hdr.pop(0.8)

free = clip.text("free space", -3.4, lane_y(1.6), 0.3, DIM, "center", "medium")
free.show(1.0, 0.5)

def ptr_x(n):          # left edge of pointer n (1-based)
    if n <= 11:
        return PX0 + PAD + HDR_W + G + (n - 1) * (PW + G)
    return PX0 + PAD + (n - 12) * (PW + G)
def ptr_lane(n):
    return 0 if n <= 11 else 1
def tup_x(n):          # right edge of tuple n
    return PX1 - PAD - ((n - 1) % 3) * (TW + G)
def tup_lane(n):
    return 5 - (n - 1) // 3

names = {1: "atom eve", 2: "invincible", 3: "omni-man"}
def insert(n, t, slow):
    p = clip.box(PW, BH, PANEL_HI, BLUE, 0.025, x=ptr_x(n) + PW / 2, y=lane_y(ptr_lane(n)), z=Z_TEXT, radius=0.06)
    clip.text("p%d" % n, 0, 0, 0.17 if n < 10 else 0.15, BLUE, "center", "bold", z=0.1, parent=p)
    p.pop(t, 0.35 if slow else 0.25)
    tx = tup_x(n) - TW / 2
    tb = clip.box(TW, BH, PANEL_HI, LINE if not slow else MUTED, 0.025, x=tx + (0.8 if slow else 0.4), y=lane_y(tup_lane(n)),
                  z=Z_TEXT, radius=0.06)
    clip.rect(0.62, BH - 0.05, LINE, x=-TW / 2 + 0.34, y=0, z=0.05, parent=tb, radius=0.05)
    clip.text("hdr", -TW / 2 + 0.34, 0, 0.13, MUTED, "center", "medium", z=0.1, parent=tb)
    lab = names.get(n, "tuple %d" % n)
    clip.text(lab, 0.32, 0, 0.2 if slow else 0.17, WHITE if slow else MUTED, "center", "medium", z=0.1, parent=tb)
    t2 = t + (0.3 if slow else 0.06)
    tb.fade(t2, 1.0, 0.3 if slow else 0.15)
    tb.move(t2, x=tx, dur=0.45 if slow else 0.25, ease="out")
    return p, tb

clip.steps([
    (0.9, "the header says where free space starts and ends"),
    (2.5, "a new row adds a 4 B line pointer at the front…"),
    (3.2, "…and its tuple at the back of the page"),
    (6.4, "they grow toward each other"),
    (8.9, "when they meet, the page is full"),
])

arrows = []
t = 2.6
for n in (1, 2, 3):
    p, tb = insert(n, t, True)
    a = clip.arrow((ptr_x(n) + PW / 2, lane_y(0) - BH / 2 - 0.04), (tup_x(n) - TW / 2 + 0.4, lane_y(5) + BH / 2 + 0.06),
                   (0, -1.4), (0, 1.4), color=BLUE, width=0.03, head=0.13)
    a.draw(t + 0.6, 0.55)
    arrows.append(a)
    t += 1.15 if n == 1 else 1.0
c1 = clip.note(3.4, "line pointers: 4 B each, grow →", ptr_x(1), PY0 + 0.38, 0.2, BLUE)
c2 = clip.note(3.9, "← tuples grow from the back", PX1, PY1 - 0.35, 0.2, MUTED, align="right")
ptr_note = clip.note(4.4, "a pointer holds the tuple's offset and length", PX0 + 0.1, PY1 - 0.35, 0.2, BLUE)

# fast fill
t = 6.4
for a in arrows:
    a.fade(t, 0.0, 0.4)
ptr_note.fade(t, 0.0, 0.3)
free.move(t + 1.0, x=-1.5, y=lane_y(1), dur=1.2, ease="inout")
for n in range(4, 15):
    insert(n, t, False)
    t += 0.19

# full
t = 8.9
gx0 = ptr_x(14) + PW + G
gx1 = tup_x(14) - TW - G
free.hide(t, 0.2)
gap = clip.rect(gx1 - gx0, BH, RED, x=(gx0 + gx1) / 2, y=lane_y(1), z=Z_FX, radius=0.06)
gap.fade(t + 0.1, 0.05, 0.25)
gapo = clip.outline(gx1 - gx0, BH, RED, 0.03, x=(gx0 + gx1) / 2, y=lane_y(1), z=Z_FX + 0.01, radius=0.06)
gapo.fade(t + 0.1, 1.0, 0.25)
gl = clip.text("full", (gx0 + gx1) / 2, lane_y(1), 0.24, RED, "center", "bold", z=Z_TOP)
gl.pop(t + 0.2, sfx="error")
clip.note(t + 0.6, "the next tuple + pointer won't fit: it goes to another page", 0.0, PY1 - 0.35 - 0.42, 0.2, RED, align="center")
c2.fade(t + 0.4, 0.0, 0.3)

clip.finish(hold=2.0)
