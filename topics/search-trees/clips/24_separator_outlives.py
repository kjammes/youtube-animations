"""24 · A separator can outlive its key.

Article (B+ trees): "Deleting from a leaf": delete 64 on the starting tree.
"""
from animkit import *
from treeview import *

clip = Clip("24_separator_outlives", "a separator outlives its key", number=24)
A = lambda: N("a", [32, 38, 61], N("l1", [8, 10]), N("l2", [32, 34]), N("l3", [38, 39]), N("l4", [61, 63]))
tv = TreeView(clip, bplus(), plus=True, k=1.08); tv.show(0.2)
st = Status(clip)
o = op(clip, 0.9, "delete 64")
clip.steps([
    (0.5, "64 is in a leaf, and in the root as a separator"),
    (2.4, "remove it from the leaf, which merges with its neighbour"),
    (5.0, "no leaf holds 64 any more, but the root still says 64"),
    (7.0, "that is fine: it only says left or right"),
    (8.6, "find 67: 67 is larger than 64, so go right"),
    (10.4, "every search still ends in the right leaf"),
])
tv.light(1.1, "r", 64, BLUE); tv.light(1.3, "l5", 64, RED)
tv.goto(2.5, N("r", [64], A(), N("b", [69, 80], N("l5", [67]), N("l6", [69, 74]), N("l7", [80, 82]))), dur=0.3, sfx="vanish")
tv.outline(2.9, "l5", AMBER)
tv.goto(3.5, N("r", [64], A(), N("b", [80], N("l5", [67, 69, 74]), N("l7", [80, 82]))), dur=0.9, into={"l6": "l5"})
tv.outline(4.6, "l5", LINE)
for n in [n for n in tv.root.walk() if not n.kids]:
    tv.outline(5.2, n.name, MUTED); tv.outline(6.4, n.name, LINE, 0.3)
st.say(5.3, "no 64 in any leaf", AMBER)
clip.sfx(5.3, "tick")
rx, ry = tv.pos["r"]
st.say(7.1, "smaller than 64: left        64 and up: right", BLUE)
o.fade(8.4, 0.0, 0.2); op(clip, 8.6, "find 67")
tv.read(8.8, "r"); tv.edge(9.1, "b"); tv.read(9.3, "b"); tv.edge(9.6, "l5"); tv.read(9.8, "l5")
tv.light(10.2, "l5", 67, GREEN); clip.sfx(10.2, "confirm")
st.say(10.4, "found", GREEN)
clip.finish(hold=2.4)
