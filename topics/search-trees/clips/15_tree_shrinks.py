"""15 · Trees shrink at the top: two merges in a row pull down the root's only key.

Article (B-trees): "Deleting and merging": delete 8 after deleting 82, 34, 80
and 67, and the note "Trees shrink at the top".
"""
from animkit import *
from treeview import *

clip = Clip("15_tree_shrinks", "trees shrink at the top", number=15)
B = lambda: N("b", [64], N("l3", [39, 61, 63]), N("l4", [69, 74]))
tv = TreeView(clip, N("r", [38], N("a", [10], N("l1", [8]), N("l2", [32])), B()), k=1.3); tv.show(0.2)
st = Status(clip)
op(clip, 0.9, "delete 8")
clip.steps([
    (0.5, "after deleting 82, 34, 80 and 67 the tree is thin"),
    (2.1, "deleting 8 empties its leaf, and 32 can't be lent"),
    (4.0, "merge: 10 comes down, and now the parent is empty"),
    (6.2, "its neighbour can't lend either: merge again"),
    (8.4, "the root's only key came down, so the root is gone"),
    (10.4, "3 levels are now 2, and every leaf moved up together"),
])
for t, n in ((1.2, "r"), (1.5, "a"), (1.8, "l1")):
    tv.read(t, n)
tv.edge(1.4, "a"); tv.edge(1.7, "l1")
tv.light(1.95, "l1", 8)
tv.goto(2.4, N("r", [38], N("a", [10], N("l1", []), N("l2", [32])), B()), dur=0.4, sfx="vanish")
tv.outline(2.9, "l1", AMBER); tv.outline(3.1, "l2", AMBER); st.say(3.0, "leaf: 0 keys, neighbour: only 1", AMBER)
tv.light(3.8, "a", 10)
tv.goto(4.3, N("r", [38], N("a", [], N("l1", [10, 32])), B()), dur=0.9, into={"l2": "l1"}, check=False)
tv.unlight(5.4, "l1", 10); tv.outline(5.4, "l1", LINE)
tv.outline(5.4, "a", AMBER); clip.sfx(5.4, "error"); st.say(5.4, "parent: 0 keys", AMBER)
tv.outline(6.3, "b", AMBER)
tv.light(6.8, "r", 38)
tv.goto(7.3, N("b", [38, 64], N("l1", [10, 32]), N("l3", [39, 61, 63]), N("l4", [69, 74])), dur=1.0, into={"a": "b", "r": "b"})
tv.edge(8.9, "l1", DIM); tv.unlight(8.9, "b", 38); tv.outline(8.9, "b", GREEN); clip.sfx(8.9, "confirm")
st.say(8.9, "3 levels → 2 levels", GREEN)
clip.finish(hold=2.6)
