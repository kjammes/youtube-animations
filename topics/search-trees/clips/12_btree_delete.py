"""12 · Deleting: from a leaf with keys to spare it just goes; a key in an
internal node is replaced by its predecessor first.

Article (B-trees): "Deleting and merging", steps 1 to 3: delete 61, then 64.
"""
from animkit import *
from treeview import *

clip = Clip("12_btree_delete", "deleting a key", number=12)
B = lambda: N("b", [80], N("l4", [67, 69, 74]), N("l5", [82]))
A = lambda l3: N("a", [32, 38], N("l1", [8, 10]), N("l2", [34]), N("l3", l3))
tv = TreeView(clip, btree(), k=1.25); tv.show(0.2)
st = Status(clip)
o = op(clip, 0.9, "delete 61")
clip.steps([
    (0.5, "every node but the root must keep at least 1 key here"),
    (2.0, "61 is in a leaf with keys to spare: remove it, done"),
    (4.6, "64 separates two children, it can't just go"),
    (6.8, "its predecessor: the largest key in the left subtree"),
    (8.8, "63 moves up and takes its place"),
    (10.4, "the order still holds, and the gap is in a leaf"),
])
for t, n in ((1.3, "r"), (1.6, "a"), (1.9, "l3")):
    tv.read(t, n)
tv.edge(1.5, "a"); tv.edge(1.8, "l3")
tv.light(2.1, "l3", 61)
tv.goto(2.8, N("r", [64], A([39, 63]), B()), dur=0.4, sfx="vanish")
st.say(3.0, "2 keys left: enough", GREEN)
tv.rest(4.2); st.clear(4.2)
o.fade(4.2, 0.0, 0.2); op(clip, 4.4, "delete 64")
tv.read(4.8, "r"); tv.light(5.0, "r", 64)
st.say(5.2, "smaller keys left of it, larger keys right of it")
tv.edge(6.9, "a"); tv.read(7.0, "a"); tv.edge(7.4, "l3"); tv.read(7.5, "l3")
tv.light(7.9, "l3", 63, GREEN); st.say(7.9, "63: the largest key smaller than 64", GREEN)
tv.goto(8.9, N("r", [63], A([39]), B()), dur=0.9)
tv.unlight(10.2, "r", 63)
tv.rest(10.3)
st.say(10.4, "left subtree < 63 < right subtree")
clip.finish(hold=2.4)
