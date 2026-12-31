"""02 · The clustered index: an internal page that only routes, three linked
leaf pages that hold the rows, and one lookup by primary key.

Article: "The table is a B+ tree" (the figure and the list under it).
"""
from cindex import *

clip = Clip("02_clustered_index", "the clustered index", number=2)
tr = ClusterTree(clip, 1.95, -0.6)
tr.show_root(0.25)
tr.show_leaves(1.9)
chips = []
for i, r in enumerate(ROWS6):
    x, y = tr.slot(i)
    c = row_chip(clip, r, x, y, tr.W - 0.24)
    c.pop(2.4 + 0.09 * i, sfx="row")
    chips.append(c)
links = tr.link(4.1)

chip = sql(clip, 5.6, "SELECT * FROM accounts WHERE id = 4;")
t = chip.t_done + 0.2
clip.steps([
    (0.4, "internal pages hold keys and child page numbers"),
    (1.9, "leaf pages hold the rows, sorted by primary key"),
    (4.0, "neighbouring leaves are linked, in both directions"),
    (t - 0.2, "4 is between 3 and 5: take the middle child"),
    (t + 1.9, "the row is in the leaf: the search is over"),
])
for k, g in enumerate(tr.keys):
    lit(g, t + 0.15 * k)
cmp_ = clip.note(t + 0.3, "3 ≤ 4 < 5", 1.65, 1.95, 0.26, RED, weight="bold")
tr.arrows[1].tint(t + 0.9, RED, 0.2)
tr.leaves[1].kids[1].tint(t + 1.1, RED, 0.3)
clip.sfx(t + 0.9, "tick")
chip_flash(chips[2], t + 1.4, WHITE, 0.05, 0.2)
clip.sfx(t + 1.4, "tick")
chip_flash(chips[3], t + 1.95, GREEN, 0.09, None)
clip.sfx(t + 1.95, "tick")
p = clip.pill("1 descent", -1.35, -2.35, 0.26, GREEN, BG, align="center")
p.pop(t + 2.4, sfx="confirm")
clip.note(t + 2.7, "id 4, rex splode, 400", -1.35 + p.w / 2 + 0.3, -2.35, 0.24, WHITE)
clip.finish(hold=2.0)
