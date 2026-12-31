"""07 · The chain of overflow pages: a 20-byte pointer to the first page, 13 pages
for 200 kB, each naming the next one. Pages are not shared: 17 kB takes two.

Article: "The chain of overflow pages".
"""
from bigvalue import *

clip = Clip("07_overflow_chain", "the chain of overflow pages", number=7)
leaf = acct_table(clip, -7.0, 2.45, "PRIMARY", "a leaf page, 16 kB", "200 kB of text", size=0.26, row_h=0.46, notes_w=15,
                  color2=RED)
leaf.show(0.15)
clip.steps([
    (0.5, "200 kB does not fit in the row"),
    (2.0, "it is written as it is, page after page: 13 overflow pages"),
    (4.6, "the record keeps a 20-byte pointer to the first page"),
    (6.6, "each page holds a part, and the number of the next page"),
    (9.2, "a page is never shared: even 17 kB takes two"),
])

W, GAPX = 0.86, 0.235
CY = -1.0
ch = Chain(clip, -7.0, CY, 13, W, 1.0, GAPX, last=0.5, size=0.26)
for i, c in enumerate(ch.cards):
    t = 2.1 + 0.15 * i
    c.show(t, 0.2, parts=False)
    c.show_parts(t + 0.12, 0.2)
    if i:
        ch.links[i - 1].draw(t, 0.18, sfx=None)
    clip.sfx(t, "tick")
clip.note(4.2, "the last 8 kB", ch.cards[-1].x, CY - 0.75, 0.22, MUTED, "center")

# the value shrinks as its pages are written
val = Block(clip, 1.1, 1.45, 5.9, 1.3, GREEN, "200 kB", 0.5)
val.show(0.7)
val.resize(2.1, 0.45, None, 1.8, "linear")
val.label.fade(3.0, 0.0, 0.3)
for q in [val.f] + val.e:
    q.fade(3.9, 0.0, 0.15)

# the pointer
leaf.set(4.7, 2, "notes", "→ page 1", BLUE)
c0 = ch.cards[0]
a2 = clip.arrow((leaf.x0 - 0.02, leaf.cell(2, "id")[1]), (c0.x - 0.12, CY + 0.54), (-0.42, 0.0), (0.0, 0.9), color=BLUE,
                width=0.05, head=0.18)
a2.draw(5.0, 0.6)

# a closer look at one page: next page numbers, and following them
zoom = clip.box(4.9, 1.9, PANEL_HI, MUTED, 0.03, x=3.55, y=1.35, radius=0.1)
zoom.show(6.7); clip.sfx(6.7, "appear")
clip.text("overflow page 1", 1.1, 2.6, 0.28, WHITE, weight="bold").rise(6.7)
zb = Block(clip, 1.35, 1.6, 4.4, 1.0, GREEN, "a little under 16 kB of the value", 0.24); zb.show(6.9)
nt = clip.text("next: page 2", 1.35, 0.72, 0.26, BLUE, weight="bold"); nt.show(7.1)
ch.cards[0].edge(6.7, WHITE)
for i in range(13):
    t = 7.3 + 0.11 * i
    ch.cards[i].read(t, 0.12, after=LINE)

# 17 kB
clip.text("a value of 17 kB", -7.0, -2.65, 0.26, WHITE, weight="bold").rise(9.3)
two = Chain(clip, -4.1, -2.65, 2, W, 1.0, GAPX, last=0.0625, size=0.26)
two.show(9.5, 0.45, 0.25)
clip.sfx(9.5, "tick"); clip.sfx(9.95, "tick")
o = clip.outline(W + 0.12, 1.12, RED, 0.035, x=two.cards[1].x, y=-2.65, z=Z_FX, radius=0.07)
o.fade(10.4, 1.0, 0.2)
clip.note(10.4, "nearly empty, but no other value may use it", -1.9, -2.65, 0.26, RED, weight="bold")
clip.finish(hold=2.4)
