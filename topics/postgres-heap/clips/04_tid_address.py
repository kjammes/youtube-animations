"""04 · A row's address is (page, line pointer): the TID, shown as ctid.
Because it names the pointer and not a byte offset, the tuple can move
inside its page without changing its address.

Article: "Pages, line pointers and tuples" (TID / ctid paragraph).
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("04_tid_address", "the row address: ctid", number=4)

sql = clip.sql(0.6, "SELECT ctid, owner FROM accounts WHERE id = 2;")

# the big ctid, one glyph at a time so 0 and 2 can light up separately
S = 1.15
x0 = -7.0
cy = 0.9
glyphs = []
for i, ch in enumerate("(0,2)"):
    g = clip.text(ch, x0 + i * clip.ADV * S, cy, S, WHITE, "left", "bold")
    glyphs.append(g)
t = sql.t_done + 0.3
for i, g in enumerate(glyphs):
    g.rise(t + 0.04 * i, 0.3)
cap = clip.text("ctid = TID, the row's address", x0, cy + 1.0, 0.22, MUTED)
cap.rise(t + 0.2)
gx = lambda i: x0 + (i + 0.5) * clip.ADV * S
l0 = clip.text("page", gx(1), cy - 1.25, 0.24, RED, "center", "bold")
l2 = clip.text("line pointer", gx(3), cy - 1.25, 0.24, BLUE, "center", "bold")
k0 = clip.line((gx(1), cy - 0.62), (gx(1), cy - 1.02), RED, 0.03)
k2 = clip.line((gx(3), cy - 0.62), (gx(3), cy - 1.02), BLUE, 0.03)

# page 0 on the right
PX0, PX1, PY0, PY1 = -0.6, 7.3, 2.15, -2.45
page = clip.box(PX1 - PX0, PY0 - PY1, PANEL, MUTED, 0.03, x=(PX0 + PX1) / 2, y=(PY0 + PY1) / 2, radius=0.12)
ptitle = clip.text("page 0", PX0, PY0 + 0.34, 0.27, WHITE, weight="bold")
page.show(t + 0.2, 0.5); ptitle.rise(t + 0.3)
BH = 0.62
ly0, ly1 = PY0 - 0.6, PY1 + 0.6
hdr = clip.box(1.7, BH, PANEL_HI, MUTED, 0.025, x=PX0 + 0.2 + 0.85, y=ly0, z=Z_TEXT, radius=0.06)
clip.text("header", 0, 0, 0.19, MUTED, "center", "medium", z=0.1, parent=hdr)
hdr.show(t + 0.4)
ptrs, tups = [], []
TW = 2.35
for n in (1, 2, 3):
    p = clip.box(0.66, BH, PANEL_HI, BLUE, 0.025, x=PX0 + 0.2 + 1.7 + 0.12 + (n - 1) * 0.76 + 0.33, y=ly0, z=Z_TEXT, radius=0.06)
    clip.text("p%d" % n, 0, 0, 0.19, BLUE, "center", "bold", z=0.1, parent=p)
    p.show(t + 0.45 + 0.05 * n)
    ptrs.append(p)
    tx = PX1 - 0.2 - TW / 2 - (n - 1) * (TW + 0.1)
    tb = clip.box(TW, BH, PANEL_HI, LINE, 0.025, x=tx, y=ly1, z=Z_TEXT, radius=0.06)
    clip.text(["atom eve", "invincible", "omni-man"][n - 1], 0, 0, 0.2, WHITE, "center", "medium", z=0.1, parent=tb)
    tb.show(t + 0.6 + 0.05 * n)
    tups.append(tb)

clip.steps([
    (t + 0.2, "every row has an address: (page number, line pointer number)"),
    (t + 2.0, "page 0 of the file…"),
    (t + 3.3, "…line pointer 2, which holds the tuple's offset and length"),
    (t + 5.6, "the tuple can move inside the page (here: compaction)…"),
    (t + 7.6, "…and its address stays (0,2)"),
])

# page number
t1 = t + 2.0
glyphs[1].tint(t1, RED, 0.25)
k0.draw(t1 + 0.05, 0.25)
l0.rise(t1 + 0.2)
ptitle.tint(t1 + 0.3, RED, 0.3)
page.kids[1].tint(t1 + 0.6, RED, 0.25)

# line pointer
t2 = t + 3.3
glyphs[3].tint(t2, BLUE, 0.25)
k2.draw(t2 + 0.05, 0.25)
l2.rise(t2 + 0.2)
p2 = ptrs[1]
p2.kids[0].tint(t2 + 0.3, "#1d3550", 0.3)
lp = clip.arrow((p2.x, ly0 - BH / 2 - 0.04), (tups[1].x, ly1 + BH / 2 + 0.06), (0, -1.2), (0, 1.2), color=BLUE, width=0.035)
lp.draw(t2 + 0.9, 0.6)
tups[1].kids[1].tint(t2 + 1.3, BLUE, 0.3)

# compaction: tuple 1 is gone, tuples 2 and 3 slide to the end of the page
t3 = t + 5.6
tups[0].hide(t3 + 0.1, 0.4)
ptrs[0].fade(t3 + 0.1, 0.3, 0.4)
lp.fade(t3 + 0.3, 0.0, 0.25)
x_t1, x_t2 = tups[0].x, tups[1].x
clip.sfx(t3 + 0.6, "whoosh")
tups[1].move(t3 + 0.6, x=x_t1, dur=0.7, ease="inout")
tups[2].move(t3 + 0.75, x=x_t2, dur=0.7, ease="inout")
lp2 = clip.arrow((p2.x, ly0 - BH / 2 - 0.04), (x_t1, ly1 + BH / 2 + 0.06), (0, -1.2), (0, 1.2), color=BLUE, width=0.035)
lp2.draw(t3 + 1.45, 0.55)
clip.note(t3 + 1.7, "only the pointer's offset changed", PX0 + 0.25, PY1 - 0.35, 0.2, BLUE)

# address unchanged
t4 = t + 7.6
for i, g in enumerate(glyphs):
    g.tint(t4 + 0.03 * i, GREEN, 0.3)
ok = clip.pill("✓ same TID", x0, cy - 2.05, 0.24, GREEN, BG, align="left")
ok.pop(t4 + 0.3, sfx="confirm")
clip.note(t4 + 0.6, "never store ctid as an id: updates change it", x0, cy - 2.7, 0.19, MUTED)

clip.finish(hold=2.0)
