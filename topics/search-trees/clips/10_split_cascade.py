"""10 · A split can make the parent too full, so the split moves up.

Article (B-trees): "Inserting and splitting": insert 22 after inserting 44,
70 and 9.
"""
from animkit import *
from treeview import *

clip = Clip("10_split_cascade", "a split can climb the tree", number=10)
B = lambda: N("b", [70, 80], N("l4", [67, 69]), N("l5", [74]), N("l6", [82]))
tail = lambda: [N("l2", [34]), N("l3", [39, 44]), N("l3b", [63])]
tv = TreeView(clip, N("r", [64], N("a", [32, 38, 61], N("l1", [8, 9, 10]), *tail()), B())); tv.show(0.2)
st = Status(clip)
op(clip, 0.9, "insert 22")
clip.steps([
    (0.5, "the first leaf is full, and so is its parent"),
    (2.1, "22 makes 4 keys in the leaf: split, 10 moves up"),
    (4.8, "now the parent has 4 keys: too many again"),
    (6.6, "split it the same way: 38 moves up to the root"),
    (9.0, "the root has room, so it stops here"),
    (10.8, "most inserts touch one leaf; now and then a split climbs"),
])
for t, n in ((1.2, "r"), (1.5, "a"), (1.8, "l1")):
    tv.read(t, n)
tv.edge(1.4, "a"); tv.edge(1.7, "l1")
tv.goto(2.2, N("r", [64], N("a", [32, 38, 61], N("l1", [8, 9, 10, 22]), *tail()), B()), dur=0.35, sfx=None)
tv.outline(2.7, "l1", AMBER); st.say(2.7, "leaf: 4 keys, room for 3", AMBER)
tv.light(3.1, "l1", 10, RED)
tv.goto(3.7, N("r", [64], N("a", [10, 32, 38, 61], N("l1", [8, 9]), N("l1b", [22]), *tail()), B()), dur=0.8, sources={"l1b": "l1"})
tv.unlight(4.8, "a", 10); tv.outline(4.6, "l1", LINE)
tv.outline(4.9, "a", AMBER); clip.sfx(4.9, "error"); st.say(4.9, "parent: 4 keys, room for 3", AMBER)
tv.light(5.8, "a", 38, RED)
tv.goto(6.7, N("r", [38, 64], N("a", [10, 32], N("l1", [8, 9]), N("l1b", [22]), N("l2", [34])),
               N("a2", [61], N("l3", [39, 44]), N("l3b", [63])), B()), dur=0.9, sources={"a2": "a"})
tv.unlight(8.6, "r", 38); tv.keys[("K", 22)].txt.tint(8.6, WHITE, 0.3)
tv.rest(8.6)
tv.outline(9.1, "r", GREEN); clip.sfx(9.1, "confirm"); st.say(9.1, "root: 2 keys, there is room", GREEN)
clip.finish(hold=2.4)
