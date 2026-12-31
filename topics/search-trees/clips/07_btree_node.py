"""07 · How a node is laid out: k keys, k + 1 child pointers, one range each.

Article (B-trees): "How a node is laid out" ([ 32 | 64 ]).
"""
from animkit import *
from treeview import *

clip = Clip("07_btree_node", "keys split the number line", number=7)
clip.steps([
    (0.4, "one node: two sorted keys, 32 and 64"),
    (2.0, "2 keys split the number line into 3 ranges"),
    (4.2, "each range gets one pointer to a subtree"),
    (6.4, "50 is between 32 and 64: only the middle one can hold it"),
    (8.8, "k keys, k + 1 pointers, at every level"),
])
NX, NY, NW, NH = 0.0, 1.75, 3.4, 1.0
node = clip.box(NW, NH, PANEL, WHITE, 0.035, x=NX, y=NY, radius=0.1)
clip.rect(0.03, NH - 0.2, LINE, x=0, y=0, z=0.05, parent=node)
clip.text("32", -NW / 4, 0, 0.5, WHITE, "center", "heavy", z=0.1, parent=node)
clip.text("64", NW / 4, 0, 0.5, WHITE, "center", "heavy", z=0.1, parent=node)
node.pop(0.4)
# number line
LY = 0.1
line = clip.line((-7.0, LY), (7.0, LY), MUTED, 0.03); line.draw(1.6, 0.6)
xs = {32: -2.3, 64: 2.3}
for i, (v, x) in enumerate(xs.items()):
    b = clip.rect(0.04, 0.34, WHITE, x=x, y=LY, z=Z_FX); b.show(2.0 + 0.1 * i)
    d = clip.arrow((-NW / 4 if v == 32 else NW / 4, NY - NH / 2 - 0.02), (x, LY + 0.24), (0, -0.4), (0, 0.4), color=MUTED, width=0.025, head=0.11)
    d.draw(2.0 + 0.1 * i, 0.4, sfx=None)
    d.fade(4.1, 0.0, 0.3)
segs, boxes = [], []
for i, (x0, x1, lab, lx) in enumerate([(-7.0, -2.3, "< 32", -5.9), (-2.3, 2.3, "32 to 64", 1.1), (2.3, 7.0, "> 64", 5.9)]):
    s = clip.rect(x1 - x0 - 0.12, 0.3, BLUE, x=(x0 + x1) / 2, y=LY, z=Z_ROW, radius=0.05)
    s.fade(2.5 + 0.2 * i, 0.10, 0.25)
    clip.sfx(2.5 + 0.2 * i, "tick")
    l = clip.text(lab, lx, LY - 0.45, 0.3, WHITE, "center", "bold"); l.rise(2.5 + 0.2 * i)
    segs.append((s, l))
vals = [["8", "10"], ["34", "39", "61"], ["67", "80"]]
arrows = []
for i, cx in enumerate((-4.65, 0.0, 4.65)):
    b = clip.box(3.4, 0.95, PANEL, LINE, 0.03, x=cx, y=-2.35, radius=0.1)
    n = len(vals[i])
    for j, v in enumerate(vals[i]):
        clip.text(v, (j - (n - 1) / 2) * 0.85, 0, 0.34, WHITE, "center", "bold", z=0.1, parent=b)
    ti = 4.3 + 0.35 * i
    gx = NX + (-NW / 2, 0, NW / 2)[i] * 0.96
    a = clip.arrow((gx, NY - NH / 2), (cx, -2.35 + 0.52), (0, -1.0) if i == 1 else (0, -0.6), (0, 0.9), color=BLUE, width=0.035)
    a.draw(ti, 0.5)
    b.rise(ti + 0.35)
    arrows.append(a); boxes.append(b)
# 50
probe = clip.pill("50 ?", 0, 2.75, 0.3, RED, BG)
probe.pop(6.5)
for i in (0, 2):
    arrows[i].fade(7.2, 0.25, 0.3); boxes[i].fade(7.2, 0.3, 0.3); segs[i][0].fade(7.2, 0.03, 0.3); segs[i][1].fade(7.2, 0.3, 0.3)
arrows[1].tint(7.2, RED, 0.2); boxes[1].kids[1].tint(7.5, RED, 0.2)
clip.sfx(7.3, "tick")
for i in (0, 2):
    arrows[i].fade(8.8, 1.0, 0.3); boxes[i].fade(8.8, 1.0, 0.3); segs[i][0].fade(8.8, 0.10, 0.3); segs[i][1].fade(8.8, 1.0, 0.3)
arrows[1].tint(8.8, BLUE, 0.2); boxes[1].kids[1].tint(8.8, LINE, 0.2)
probe.fade(8.8, 0.0, 0.2)
clip.finish(hold=2.4)
