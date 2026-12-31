"""14 · Merge: no neighbour can spare a key, so the separator comes down and
two nodes become one.

Article (B-trees): "Deleting and merging": delete 39 after deleting 61 and 63.
"""
from animkit import *
from treeview import *

clip = Clip("14_merge", "merge with a neighbour", number=14)
B = lambda: N("b", [80], N("l4", [67, 69, 74]), N("l5", [82]))
tv = TreeView(clip, N("r", [64], N("a", [32, 38], N("l1", [8, 10]), N("l2", [34]), N("l3", [39])), B()), k=1.25); tv.show(0.2)
st = Status(clip)
op(clip, 0.9, "delete 39")
clip.steps([
    (0.5, "61 and 63 are already gone, and now 39 goes too"),
    (2.4, "the leaf is empty, so look at the neighbour"),
    (4.2, "34 is its only key: nothing to spare"),
    (6.0, "merge: the separator 38 comes down"),
    (8.2, "two leaves and a separator are now one leaf"),
    (10.2, "the parent lost a key, but still has one"),
])
for t, n in ((1.2, "r"), (1.5, "a"), (1.8, "l3")):
    tv.read(t, n)
tv.edge(1.4, "a"); tv.edge(1.7, "l3")
tv.light(1.95, "l3", 39)
tv.goto(2.5, N("r", [64], N("a", [32, 38], N("l1", [8, 10]), N("l2", [34]), N("l3", [])), B()), dur=0.4, sfx="vanish")
tv.outline(3.0, "l3", AMBER); st.say(3.0, "0 keys: too empty", AMBER)
tv.read(4.2, "l2", AMBER); st.say(4.3, "1 key, the minimum: it can't lend", AMBER)
tv.light(6.0, "a", 38, RED); st.clear(6.0)
tv.goto(6.6, N("r", [64], N("a", [32], N("l1", [8, 10]), N("l2", [34, 38])), B()), dur=1.0, into={"l3": "l2"})
tv.unlight(8.3, "l2", 38)
tv.outline(8.3, "l2", GREEN); clip.sfx(8.3, "confirm"); st.say(8.3, "34 and 38 share a leaf", GREEN)
tv.outline(8.3, "r", LINE); tv.edge(8.3, "a", DIM)
tv.outline(10.2, "a", GREEN)
clip.finish(hold=2.4)
