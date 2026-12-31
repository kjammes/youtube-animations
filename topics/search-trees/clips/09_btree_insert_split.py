"""09 · Insert: a leaf with room takes the key; a full leaf splits and its
middle key moves up.

Article (B-trees): "Inserting and splitting": insert 35, then 44.
"""
from animkit import *
from treeview import *

clip = Clip("09_btree_insert_split", "insert, and split when full", number=9)
tv = TreeView(clip, btree(), k=1.22); tv.show(0.2)
st = Status(clip)
o = op(clip, 0.9, "insert 35")
clip.steps([
    (0.5, "a new key always goes into a leaf"),
    (2.0, "35 belongs next to 34, and there is room: done"),
    (4.2, "44 belongs next to 39, but that leaf is full"),
    (6.4, "4 keys, room for 3: the leaf has to split"),
    (8.2, "the middle key, 61, moves up into the parent"),
    (10.2, "left keys stay, right keys go to a new node"),
])
for t, n in ((1.2, "r"), (1.5, "a"), (1.8, "l2")):
    tv.read(t, n)
tv.edge(1.4, "a"); tv.edge(1.7, "l2")
B = lambda: N("b", [80], N("l4", [67, 69, 74]), N("l5", [82]))
tv.goto(2.2, N("r", [64], N("a", [32, 38], N("l1", [8, 10]), N("l2", [34, 35]), N("l3", [39, 61, 63])), B()), sfx=None)
st.say(2.6, "2 of 3 slots used", GREEN)
tv.rest(3.9); st.clear(3.9)
tv.keys[("K", 35)].txt.tint(3.9, WHITE, 0.3)
o.fade(3.9, 0.0, 0.2); op(clip, 4.1, "insert 44")
for t, n in ((4.4, "r"), (4.7, "a"), (5.0, "l3")):
    tv.read(t, n)
tv.edge(4.6, "a"); tv.edge(4.9, "l3")
tv.goto(5.5, N("r", [64], N("a", [32, 38], N("l1", [8, 10]), N("l2", [34, 35]), N("l3", [39, 44, 61, 63])), B()), dur=0.35, sfx=None)
tv.outline(6.2, "l3", AMBER); clip.sfx(6.2, "error")
st.say(6.4, "4 keys: one too many", AMBER)
tv.light(7.4, "l3", 61, RED)
tv.goto(8.3, N("r", [64], N("a", [32, 38, 61], N("l1", [8, 10]), N("l2", [34, 35]), N("l3", [39, 44]), N("l3b", [63])), B()),
        dur=0.9, sources={"l3b": "l3"})
tv.rest(9.4)
st.say(9.3, "the parent has room for 61: done", GREEN)
tv.unlight(10.4, "a", 61); tv.keys[("K", 44)].txt.tint(10.4, WHITE, 0.3)
tv.outline(10.3, "l3", GREEN); tv.outline(10.45, "l3b", GREEN)
clip.finish(hold=2.4)
