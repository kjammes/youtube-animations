"""11 · Trees grow at the top: when the root splits, its middle key becomes a
new root, and every leaf is still at the same depth.

Article (B-trees): "Inserting and splitting" (last case) and the note "Trees
grow at the top". The small tree is the left part of the widget's keys.
"""
from animkit import *
from treeview import *

clip = Clip("11_root_split", "trees grow at the top", number=11)
tv = TreeView(clip, N("r", [32, 38, 64], N("l1", [8, 10]), N("l2", [34]), N("l3", [39, 61, 63]), N("l4", [67, 69, 74])),
              k=1.25, ys=(1.9, 0.1, -1.7)); tv.show(0.2)
st = Status(clip, y=-2.8)
op(clip, 0.9, "insert 44")
clip.steps([
    (0.5, "two levels, and the root is full"),
    (2.1, "44 splits the leaf, and 61 moves up"),
    (4.6, "the root now has 4 keys, and there is no parent above it"),
    (6.6, "its middle key becomes a new root"),
    (8.8, "the tree is one level taller, from the top"),
    (10.4, "every leaf is still at the same depth"),
])
tv.read(1.3, "r"); tv.read(1.7, "l3"); tv.edge(1.6, "l3")
tv.goto(2.2, N("r", [32, 38, 64], N("l1", [8, 10]), N("l2", [34]), N("l3", [39, 44, 61, 63]), N("l4", [67, 69, 74])), dur=0.35, sfx=None)
tv.outline(2.7, "l3", AMBER); st.say(2.7, "leaf: 4 keys, room for 3", AMBER)
tv.light(3.0, "l3", 61)
tv.goto(3.6, N("r", [32, 38, 61, 64], N("l1", [8, 10]), N("l2", [34]), N("l3", [39, 44]), N("l3b", [63]), N("l4", [67, 69, 74])),
        dur=0.8, sources={"l3b": "l3"})
tv.outline(4.5, "l3", LINE)
tv.outline(4.7, "r", AMBER); clip.sfx(4.7, "error"); st.say(4.7, "root: 4 keys, room for 3", AMBER)
tv.goto(6.7, N("top", [61], N("r", [32, 38], N("l1", [8, 10]), N("l2", [34]), N("l3", [39, 44])),
               N("r2", [64], N("l3b", [63]), N("l4", [67, 69, 74]))), dur=0.9, sources={"r2": "r", "top": "r"})
tv.unlight(8.6, "top", 61); tv.keys[("K", 44)].txt.tint(8.6, WHITE, 0.3)
tv.rest(8.0); tv.outline(8.4, "top", GREEN); clip.sfx(8.4, "confirm")
st.say(8.6, "2 levels → 3 levels", GREEN)
x0, x1 = tv.pos["l1"][0] - tv.W / 2, tv.pos["l4"][0] + tv.W / 2
ln = clip.line((x0, -2.25), (x1, -2.25), GREEN, 0.03); ln.draw(10.5, 0.6)
clip.finish(hold=2.4)
