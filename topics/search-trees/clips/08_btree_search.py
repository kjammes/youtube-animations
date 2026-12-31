"""08 · Searching a B-tree: one page read per level. Some searches stop early.

Article (B-trees): "Searching": 50 on the starting tree (missing), then 38
(found in an internal node).
"""
from animkit import *
from treeview import *

clip = Clip("08_btree_search", "searching: one page per level", number=8)
tv = TreeView(clip, btree(), k=1.25); tv.show(0.2)
cnt = Counter(clip, 0.8)
st = Status(clip)
o = op(clip, 0.9, "find 50")
clip.steps([
    (0.5, "14 keys, at most 3 per node, one node per page"),
    (2.0, "read the root: 50 is smaller than 64, go left"),
    (3.6, "50 is larger than 38: take the last pointer"),
    (5.2, "a leaf without 50: it is not in the tree"),
    (7.4, "now 38: root first, then the next level"),
    (9.6, "found in an internal node, no leaf read"),
])
tv.read(2.0, "r"); cnt.set(2.1, 1); tv.light(2.3, "r", 64, hold=0.8); tv.edge(2.9, "a"); st.say(2.3, "50 < 64")
tv.read(3.6, "a"); cnt.set(3.7, 2); tv.light(3.9, "a", 38, hold=0.8); tv.edge(4.5, "l3"); st.say(3.9, "50 > 38")
tv.read(5.2, "l3"); cnt.set(5.3, 3)
tv.light(5.5, "l3", 39, hold=0.6); tv.light(5.7, "l3", 61, hold=0.6)
st.say(5.7, "39 < 50 < 61, and no pointers below: not found", AMBER)
tv.rest(7.2); st.clear(7.2)
o.fade(7.2, 0.0, 0.2)
op(clip, 7.4, "find 38")
cnt.set(7.4, 0)
tv.read(7.8, "r"); cnt.set(7.9, 1); tv.edge(8.4, "a")
tv.read(9.0, "a"); cnt.set(9.1, 2)
tv.light(9.6, "a", 38, GREEN); clip.sfx(9.6, "confirm")
st.say(9.7, "every key is stored once, some of them above the leaves", GREEN)
clip.finish(hold=2.4)
