"""06 · Where binary search falls short: on disk every jump is another page.

Article (B-trees): "Where binary search falls short".
"""
from animkit import *
from treeview import *

clip = Clip("06_disk_reads", "every jump reads another page", number=6)
clip.steps([
    (0.4, "a billion sorted values, on disk in pages of a few kB"),
    (2.2, "each comparison jumps to another place in the file"),
    (4.6, "so each jump reads a different page: 30 reads"),
    (6.9, "a B-tree puts many sorted keys in one page"),
    (9.2, "read a page once, search inside it, follow one pointer"),
])
# --- the array on disk ---------------------------------------------------------
Y, X0, W, NP = 1.35, -7.2, 14.4, 48
h1 = clip.text("binary search over the array", -7.2, 2.75, 0.3, WHITE, weight="bold"); h1.rise(0.2)
pw = W / NP
pages = []
for i in range(NP):
    p = clip.rect(pw - 0.05, 0.55, LINE, x=X0 + pw * (i + 0.5), y=Y, z=Z_ROW, radius=0.03)
    p.fade(0.3 + 0.012 * i, 1.0, 0.2)
    pages.append(p)
clip.sfx(0.3, "appear")
num = clip.text("0", 5.75, 2.75, 0.42, WHITE, "right", "heavy"); num.show(0.8)
clip.text("page reads", 7.2, 2.75, 0.22, MUTED, "right", "medium").show(0.8)
jumps = [24, 36, 30, 33, 31, 32]
t, prev = 2.3, None
for k, pg in enumerate(jumps):
    tk = t + 0.38 * k
    x = X0 + pw * (pg + 0.5)
    if prev is not None:
        d = abs(x - prev)
        a = clip.arrow((prev, Y + 0.32), (x, Y + 0.32), (0, 0.25 + 0.12 * d), (0, 0.25 + 0.12 * d), color=RED, width=0.03, head=0.12)
        a.draw(tk - 0.1, 0.25, sfx=None)
        a.fade(tk + 0.75, 0.0, 0.3)
    pages[pg].tint(tk + 0.1, RED, 0.12)
    clip.sfx(tk + 0.1, "tick")
    num = num.swap(tk + 0.1, str(k + 1), WHITE, dur=0.2, sfx=None)
    prev = x
for k, v in enumerate([9, 13, 18, 24, 30]):
    num = num.swap(4.75 + 0.24 * k, str(v), RED if v == 30 else WHITE, dur=0.18, sfx="tick")
clip.note(5.9, "too slow for thousands of lookups a second", X0, 0.7, 0.24, RED)

# --- the B-tree -----------------------------------------------------------------
div = clip.line((-7.2, 0.25), (7.2, 0.25), LINE, 0.02); div.draw(6.7, 0.6)
h2 = clip.text("B-tree: one node is one page", -7.2, -0.25, 0.3, WHITE, weight="bold"); h2.rise(6.9)
NW, NK = 5.6, 14
g = clip.box(NW, 0.85, PANEL, MUTED, 0.03, x=-4.4, y=-1.35, radius=0.08)
for i in range(NK):
    clip.rect(0.3, 0.5, PANEL_HI, x=-NW / 2 + 0.25 + i * (NW - 0.5) / (NK - 1), y=0, z=0.05, parent=g, radius=0.03)
g.rise(7.1, sfx="appear")
clip.note(7.5, "hundreds of sorted keys", -7.2, -2.05, 0.22, MUTED)
tt = 8.0
for m in (7, 11, 9):
    g.kids[2 + m].tint(tt, WHITE if m != 9 else RED, 0.12)
    if m != 9:
        g.kids[2 + m].tint(tt + 0.3, MUTED, 0.2)
    clip.sfx(tt, "tick")
    tt += 0.3
clip.note(8.3, "searched in memory", -7.2, -2.45, 0.22, WHITE)
x9 = -4.4 - NW / 2 + 0.25 + 9 * (NW - 0.5) / (NK - 1)
down = clip.box(NW, 0.85, PANEL, MUTED, 0.03, x=4.2, y=-2.25, radius=0.08)
for i in range(NK):
    clip.rect(0.3, 0.5, PANEL_HI, x=-NW / 2 + 0.25 + i * (NW - 0.5) / (NK - 1), y=0, z=0.05, parent=down, radius=0.03)
a = clip.arrow((x9, -1.8), (4.2 - NW / 2 - 0.06, -2.25), (0, -0.35), (-1.2, 0), color=BLUE, width=0.035)
a.draw(9.3, 0.5)
down.rise(9.6, sfx="tick")
clip.note(10.0, "the next page", 4.2 - NW / 2, -1.45, 0.22, BLUE)
clip.finish(hold=2.2)
