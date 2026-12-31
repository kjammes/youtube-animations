"""05 · Inside a 16 kB index page: headers (94 B) at the front, records after
them, the page directory growing from the back, an 8 B trailer at the end.

Article: "Inside a page" (the page diagram and the list under it).
"""
from cindex import *

clip = Clip("05_page_layout", "inside a 16 kB page", number=5)
PX, PT, PB, PAD, LANES, G = 6.6, 2.35, -2.75, 0.22, 6, 0.1
LH = (PT - PB - 2 * PAD) / LANES
BH = LH * 0.78
def lane(i):
    return PT - PAD - LH * (i + 0.5)
L, R = -PX + PAD, PX - PAD
RW = (R - L - 6 * G) / 7

page = clip.box(2 * PX, PT - PB, PANEL, MUTED, 0.03, x=0, y=(PT + PB) / 2, radius=0.12)
page.show(0.2, 0.5)
clip.text("one index page", -PX, PT + 0.38, 0.3, WHITE, weight="bold").rise(0.3)
size = clip.text("16 kB", -PX + 15 * clip.ADV * 0.3, PT + 0.38, 0.24, MUTED, weight="medium")
size.rise(0.35)
clip.note(0.9, "twice the size of a PostgreSQL page", -PX + 21 * clip.ADV * 0.3 + 0.1, PT + 0.38, 0.2, MUTED).hide(3.4)
free = clip.text("free space", 0, (lane(2) + lane(3)) / 2, 0.34, DIM, "center", "medium")
free.show(1.0, 0.5)

HW = 2 * RW + G
hdr = cell(clip, "", L + HW / 2, lane(0), HW, BH)
clip.text("headers", 0, 0.13, 0.23, WHITE, "center", "bold", z=0.1, parent=hdr)
clip.text("94 B", 0, -0.15, 0.18, MUTED, "center", "medium", z=0.1, parent=hdr)
hdr.pop(1.9)
hn = clip.note(2.4, "page number · previous and next page · number of records · free space start", -PX, PB - 0.35, 0.2, MUTED)

SW = 0.62
infs = []
for j, nm in enumerate(("inf", "sup")):
    c = cell(clip, nm, L + HW + G + SW / 2 + j * (SW + 0.05), lane(0), SW, BH, 0.19, ink=MUTED)
    c.pop(4.2 + 0.1 * j)
    infs.append(c)
TW = 1.5
trl = cell(clip, "", R - TW / 2, lane(5), TW, BH)
clip.text("trailer", 0, 0.13, 0.21, WHITE, "center", "bold", z=0.1, parent=trl)
clip.text("8 B", 0, -0.15, 0.18, MUTED, "center", "medium", z=0.1, parent=trl)

DW = 0.5
nslot = [0]
def slot(t):
    x = R - TW - G - DW / 2 - nslot[0] * (DW + 0.06)
    c = cell(clip, "", x, lane(5), DW, BH, stroke=BLUE)
    clip.text("2 B", 0, 0, 0.17, BLUE, "center", "medium", z=0.1, parent=c)
    c.pop(t, 0.3)
    nslot[0] += 1
slot(4.5); slot(4.6)

def pos(n):                 # record n (0-based): 4 fit beside the headers and inf / sup, then 7 a lane
    x1 = L + HW + G + 2 * (SW + 0.05) + G
    w0 = (R - x1 - 3 * G) / 4
    if n < 4:
        return x1 + w0 / 2 + n * (w0 + G), lane(0), w0
    n -= 4
    return L + RW / 2 + (n % 7) * (RW + G), lane(1 + n // 7), RW

def record(n, t, slow):
    x, y, w = pos(n)
    c = cell(clip, "record %d" % (n + 1), x + (0.5 if slow else 0.3), y, w, BH, 0.19, ink=WHITE if slow else MUTED, weight="medium",
             stroke=MUTED if slow else LINE)
    c.fade(t, 1.0, 0.2)
    c.move(t, x=x, dur=0.4 if slow else 0.25)
    clip.sfx(t, "row")

t = 5.3
for n in range(3):
    record(n, t + 0.45 * n, True)
rn = clip.note(t + 0.3, "records →", PX, PT + 0.38, 0.22, WHITE, align="right")
hn.hide(6.9)
dn = clip.note(7.0, "← page directory: one slot per group of records", R - TW - G, PB - 0.35, 0.2, BLUE, align="right")
free.move(7.6, x=-1.2, y=lane(4), dur=1.6, ease="inout")
t = 7.2
for n in range(3, 21):
    record(n, t, False)
    if n + 1 in (8, 12, 16, 20):
        slot(t + 0.05)
    t += 0.13
trl.pop(9.9)
clip.note(10.4, "catches a damaged page", R, PB - 0.35, 0.2, WHITE, align="right")
dn.hide(10.2, 0.2)
clip.steps([
    (0.4, "InnoDB reads and writes whole pages"),
    (1.9, "the headers describe the page and link it to its neighbours"),
    (4.1, "two fixed records, then the rows, from the front"),
    (6.9, "the directory grows from the back, towards the records"),
    (9.8, "the last 8 bytes are the trailer"),
])
clip.finish(hold=2.1)
