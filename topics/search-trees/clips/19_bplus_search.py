"""19 · Searching a B+ tree always ends in a leaf; an equal separator sends the
search right.

Article (B+ trees): "Searching always ends at a leaf": search 64.
"""
from animkit import *
from treeview import *

clip = Clip("19_bplus_search", "every search ends in a leaf", number=19)
tv = TreeView(clip, bplus(), plus=True, k=1.08); tv.show(0.2)
cnt = Counter(clip, 0.8)
st = Status(clip)
op(clip, 0.9, "find 64")
clip.steps([
    (0.5, "64 is in the root, but only as a separator"),
    (2.1, "separator 64: smaller keys left, 64 and up right"),
    (4.2, "equal goes right, and keeps going down"),
    (6.2, "64 is smaller than 69: take the first pointer"),
    (7.8, "found, in a leaf, where the row is"),
    (9.6, "every lookup reads exactly one node per level"),
])
tv.read(2.1, "r"); cnt.set(2.2, 1); tv.light(2.6, "r", 64, BLUE)
st.say(2.6, "left: < 64        right: ≥ 64", BLUE)
tv.edge(4.4, "b"); st.say(4.4, "64 = 64, so right")
tv.read(5.0, "b"); cnt.set(5.1, 2)
tv.unlight(5.4, "r", 64)
tv.light(6.2, "b", 69, BLUE, hold=0.8); st.say(6.2, "64 < 69"); tv.edge(6.9, "l5")
tv.read(7.6, "l5"); cnt.set(7.7, 3)
tv.light(8.0, "l5", 64, GREEN); clip.sfx(8.0, "confirm")
st.say(8.1, "a B-tree would have stopped at the root", MUTED)
y = [tv.ys[0], tv.ys[1], tv.ys[2]]
for i, yy in enumerate(y):
    p = clip.pill("read %d" % (i + 1), 7.3, yy + (0 if i < 2 else 0.62), 0.2, GREEN, BG, align="right")
    p.pop(9.7 + 0.2 * i, sfx="pop")
st.say(9.7, "a cost the query planner can predict", GREEN)
clip.finish(hold=2.4)
