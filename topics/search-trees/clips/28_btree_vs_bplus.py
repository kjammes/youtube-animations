"""28 · B-tree or B+ tree: what each one is good at.

Article (B+ trees): "B-tree or B+ tree?" (table and last paragraph).
"""
from animkit import *
from treeview import *

clip = Clip("28_btree_vs_bplus", "B-tree or B+ tree?", number=28)
clip.steps([
    (0.4, "two trees, one difference: where the keys live"),
    (2.6, "a B-tree can stop early on a point lookup"),
    (4.6, "a B+ tree fits more children in every page"),
    (6.4, "and a range is one descent, then along the leaves"),
    (8.4, "MySQL and PostgreSQL both build on the B+ tree"),
    (10.2, "in the docs, \"B-tree\" usually means some kind of B+ tree"),
])
X = [-7.2, -3.95, 1.85]
CW = 5.55
rows = [
    ("keys live", "once each, at any level", "in the leaves, copies above", None, 0.9),
    ("point lookup", "can stop early", "one node per level", 0, 2.7),
    ("fan-out", "lower: nodes hold rows", "higher: only keys", 1, 4.7),
    ("range scan", "up and down the tree", "along the leaf chain", 1, 6.5),
    ("used by", "–", "InnoDB, PostgreSQL (modified)", 1, 8.5),
]
for i, n in enumerate(("B-tree", "B+ tree")):
    clip.text(n, X[1 + i] + 0.3, 2.65, 0.44, WHITE, weight="heavy").rise(0.3 + 0.1 * i, sfx="pop")
RH = 0.98
for r, (lab, a, b, win, t) in enumerate(rows):
    y = 1.75 - r * RH
    clip.text(lab, X[0], y, 0.26, MUTED, weight="medium").rise(t)
    for i, body in enumerate((a, b)):
        g = clip.box(CW, RH - 0.16, PANEL, LINE, 0.025, x=X[1 + i] + CW / 2, y=y, radius=0.08)
        tx = clip.text(body, -CW / 2 + 0.3, 0, 0.26, WHITE, "left", "medium", z=0.1, parent=g)
        g.rise(t + 0.1 + 0.1 * i, sfx="row" if i == 0 else None)
        if win is not None:
            if i == win:
                g.kids[1].tint(t + 0.8, GREEN, 0.25); tx.tint(t + 0.8, GREEN, 0.25)
            else:
                tx.tint(t + 0.8, MUTED, 0.25)
    if win is not None:
        clip.sfx(t + 0.8, "tick")
clip.finish(hold=2.6)
