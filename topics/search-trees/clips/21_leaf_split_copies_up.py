"""21 · A leaf split copies a key up; an internal split moves one up.

Article (B+ trees): "Splitting a leaf copies a key up": insert 35 after
inserting 33.
"""
from animkit import *
from treeview import *

clip = Clip("21_leaf_split_copies_up", "a leaf split copies a key up", number=21)
B = lambda: N("b", [69, 80], N("l5", [64, 67]), N("l6", [69, 74]), N("l7", [80, 82]))
rest = lambda: [N("l3", [38, 39]), N("l4", [61, 63])]
tv = TreeView(clip, N("r", [64], N("a", [32, 38, 61], N("l1", [8, 10]), N("l2", [32, 33, 34]), *rest()), B()), plus=True)
tv.show(0.2)
st = Status(clip)
op(clip, 0.9, "insert 35")
clip.steps([
    (0.5, "35 belongs in a leaf that is already full"),
    (2.2, "split it: every key has to stay in a leaf"),
    (3.9, "so a copy of 34 goes up, and 34 itself stays"),
    (6.0, "the new leaf joins the chain"),
    (7.6, "the parent is too full now, and splits as well"),
    (9.4, "an internal node keeps nothing behind: 38 moves up"),
])
for t, n in ((1.1, "r"), (1.35, "a"), (1.6, "l2")):
    tv.read(t, n)
tv.edge(1.3, "a"); tv.edge(1.55, "l2")
tv.goto(2.0, N("r", [64], N("a", [32, 38, 61], N("l1", [8, 10]), N("l2", [32, 33, 34, 35]), *rest()), B()), dur=0.3, sfx=None)
tv.outline(2.4, "l2", AMBER); st.say(2.4, "4 keys, room for 3", AMBER)
tv.light(3.4, "l2", 34, BLUE)
tv.goto(4.0, N("r", [64], N("a", [32, 34, 38, 61], N("l1", [8, 10]), N("l2", [32, 33]), N("l2b", [34, 35]), *rest()), B()),
        dur=1.0, sources={"l2b": "l2"}, key_from={("S", 34): ("K", 34)})
tv.light(5.1, "a", 34, BLUE); st.say(5.1, "34 is in a leaf and in the parent: a copy", BLUE)
tv.outline(5.2, "l2", LINE)
for (a, b, *_), arr in tv.links.items():
    if (a, b) in (("l2", "l2b"), ("l2b", "l3")):
        arr.tint(6.1, GREEN, 0.2); arr.tint(7.3, BLUE, 0.3)
clip.sfx(6.1, "draw")
tv.unlight(7.4, "a", 34); tv.unlight(7.4, "l2b", 34)
tv.outline(7.6, "a", AMBER); clip.sfx(7.6, "error"); st.say(7.6, "parent: 4 keys, room for 3", AMBER)
tv.light(8.8, "a", 38, RED)
tv.goto(9.5, N("r", [38, 64], N("a", [32, 34], N("l1", [8, 10]), N("l2", [32, 33]), N("l2b", [34, 35])), N("a2", [61], *rest()), B()),
        dur=0.9, sources={"a2": "a"})
tv.rest(10.6); tv.unlight(11.0, "r", 38)
tv.keys[("K", 35)].txt.tint(10.6, WHITE, 0.3)
st.say(10.6, "leaf: copy up        internal node: move up", GREEN)
clip.finish(hold=2.2)
