"""18 · From B-tree to B+ tree: every key goes to a leaf, copies stay above as
separators, and the leaves are linked.

Article (B+ trees): "Two small changes". Both trees are the widgets' starting
trees (the same 14 keys).
"""
from animkit import *
from treeview import *

clip = Clip("18_bplus_two_changes", "a B+ tree is two small changes", number=18)
tv = TreeView(clip, btree(), k=1.08, chain=False); tv.show(0.2)
st = Status(clip)
name = op(clip, 0.4, "B-tree", WHITE)
clip.steps([
    (0.5, "a B-tree: every key once, at any level"),
    (2.2, "change 1: every key moves down into a leaf"),
    (4.8, "copies stay above as separators that point the way"),
    (7.0, "change 2: each leaf points to the next one"),
    (9.2, "the bottom level reads like one long sorted list"),
])
for n, k in (("r", 64), ("a", 32), ("a", 38), ("b", 80)):
    tv.light(2.3, n, k, RED)
tv.plus = True
S = lambda k: ("S", k)
tv.goto(3.0, N("r", [64],
               N("a", [32, 38, 61], N("l1", [8, 10]), N("l2", [32, 34]), N("l3", [38, 39]), N("l3b", [61, 63])),
               N("b", [69, 80], N("l4", [64, 67]), N("l4b", [69, 74]), N("l5", [80, 82]))),
        dur=1.2, sources={"l3b": "l3", "l4b": "l4"}, key_from={S(k): ("K", k) for k in (64, 32, 38, 61, 69, 80)})
name.swap(3.0, "B+ tree", WHITE)
for n, k in (("l4", 64), ("l2", 32), ("l3", 38), ("l5", 80)):
    tv.unlight(4.5, n, k)
for i, (n, k) in enumerate((("r", 64), ("a", 32), ("a", 38), ("a", 61), ("b", 69), ("b", 80))):
    tv.light(4.9 + 0.12 * i, n, k, BLUE, hold=0.9)
    clip.sfx(4.9 + 0.12 * i, "tick")
st.say(5.2, "separators: copies of keys, no rows", BLUE)
st.clear(6.9)
tv.chain_on = True
tv._chain_items(tv.leaf_order, tv.pos)
for i, a in enumerate(tv.links.values()):
    a.draw(7.2 + 0.2 * i, 0.3)
t = 9.3
for n in [n for n in tv.root.walk() if not n.kids]:
    for k in n.keys:
        tv.light(t, n.name, k, GREEN, hold=0.35)
        clip.sfx(t, "tick")
        t += 0.13
st.say(9.4, "8  10  32  34  38  39  61  63  64  67  69  74  80  82", GREEN)
clip.finish(hold=2.0)
