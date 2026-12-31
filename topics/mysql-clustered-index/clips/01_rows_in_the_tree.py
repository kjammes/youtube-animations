"""01 · There is no heap beside an index: the rows drop into the leaves of the
primary key's B+ tree, and that tree is the table.

Article: "Where the rows go".
"""
from cindex import *

clip = Clip("01_rows_in_the_tree", "where the rows go", number=1)
tr = ClusterTree(clip, 2.5, 0.75)
tr.show_root(0.2)
tr.show_leaves(0.45)

# phase 1: a heap table: the leaves hold keys and TIDs, the rows are in a pile
HEAP = [2, 4, 6, 5, 1, 3]                      # ids in heap order: line pointers 1..6
W = tr.W - 0.24
kt, tids, chips = [], [], {}
for i, r in enumerate(ROWS6):
    x, y = tr.slot(i)
    a = clip.text(str(r[0]), x - W / 2 + 0.2, y, 0.23, WHITE, "left", "bold")
    b = clip.text("(0,%d)" % (HEAP.index(r[0]) + 1), x + W / 2 - 0.2, y, 0.23, BLUE, "right", "medium")
    a.show(0.9 + 0.05 * i); b.show(0.95 + 0.05 * i)
    kt.append(a); tids.append(b)
hy = -2.05
heap = clip.box(14.2, 1.42, PANEL, LINE, 0.03, x=0, y=hy, radius=0.1)
hl = clip.text("heap", -7.08, hy + 0.98, 0.26, WHITE, "left", "bold")
hn = clip.text("rows in no order", -7.08 + 5 * clip.ADV * 0.26, hy + 0.98, 0.2, MUTED)
heap.show(1.5); hl.show(1.55); hn.show(1.6)
for k, i in enumerate(HEAP):
    c = row_chip(clip, ROWS6[i - 1], tr.xs[k % 3], hy + 0.28 - 0.56 * (k // 3), W)
    c.pop(1.7 + 0.07 * k)
    chips[i] = c
ptr = []
for j, i in enumerate((2, 4, 6)):
    x = tr.xs[j] + W / 2 - 0.55
    a = clip.arrow((x, tr.y_leaf - tr.H / 2 - 0.02), (x, hy + 0.53), (0, -0.3), (0, 0.3), color=BLUE, width=0.035, head=0.14)
    a.draw(2.5 + 0.12 * j, 0.35)
    ptr.append(a)

t = 4.6
clip.steps([
    (0.5, "PostgreSQL: the index holds keys and addresses"),
    (2.3, "the rows are somewhere else, in a heap"),
    (t, "InnoDB has no heap"),
    (t + 1.5, "each row lives in the primary key index, next to its key"),
    (t + 4.2, "the leaf pages hold the complete rows"),
])
for a in ptr:
    a.unwind(t, 0.35)
for b in tids:
    b.hide(t + 0.15)
bar = clip.bar(0.78, 0.05, RED, x=-7.14, y=hy + 0.98, z=Z_TOP)
bar.obj.scale.x = 0.001
bar.fade(t + 0.3, 1.0, 0.05); bar.scale_x(t + 0.3, 1.0, 0.3)
clip.sfx(t + 0.3, "strike")
hn.hide(t + 0.3)

t2 = t + 1.6
clip.sfx(t2, "whoosh")
for i in range(6):
    x, y = tr.slot(i)
    c = chips[i + 1]
    ti = t2 + 0.22 * i
    c.move(ti, x=x, y=y, dur=0.6, ease="inout")
    kt[i].hide(ti + 0.45, 0.15)
    clip.sfx(ti + 0.5, "tick")
    chip_flash(c, ti + 0.5, hold=0.6)
heap.hide(t2 + 1.7); hl.hide(t2 + 1.7); bar.hide(t2 + 1.7)

t3 = t + 4.2
for b in tr.leaves:
    b.kids[1].tint(t3, GREEN, 0.4)
h = clip.text("the tree is the table", 0, -1.55, 0.56, WHITE, "center", "heavy")
h.pop(t3 + 0.6, sfx="confirm")
clip.note(t3 + 1.2, "InnoDB calls it the clustered index", 0, -2.3, 0.26, MUTED, align="center")
clip.finish(hold=2.4)
