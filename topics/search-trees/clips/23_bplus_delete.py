"""23 · Deleting from a leaf: merge drops a separator, borrowing moves a key
straight across.

Article (B+ trees): "Deleting from a leaf": delete 10, then 39.
"""
from animkit import *
from treeview import *

clip = Clip("23_bplus_delete", "deleting from a leaf", number=23)
B = lambda: N("b", [69, 80], N("l5", [64, 67]), N("l6", [69, 74]), N("l7", [80, 82]))
tv = TreeView(clip, bplus(), plus=True, k=1.08); tv.show(0.2)
st = Status(clip)
o = op(clip, 0.9, "delete 10")
clip.steps([
    (0.5, "every delete starts in a leaf, and a leaf keeps at least 2"),
    (2.2, "8 is alone, and the neighbour can't spare a key"),
    (4.0, "merge: the separator 32 is simply dropped"),
    (6.3, "delete 39: 38 is alone, but the left leaf has 3 keys"),
    (8.6, "34 moves straight across, not through the parent"),
    (10.4, "and the separator becomes a copy of 34"),
])
tv.edge(1.3, "a"); tv.edge(1.5, "l1"); tv.read(1.6, "l1"); tv.light(1.8, "l1", 10)
tv.goto(2.3, N("r", [64], N("a", [32, 38, 61], N("l1", [8]), N("l2", [32, 34]), N("l3", [38, 39]), N("l4", [61, 63])), B()),
        dur=0.3, sfx="vanish")
tv.outline(2.7, "l1", AMBER); tv.outline(3.0, "l2", AMBER); st.say(2.8, "1 key: below half full", AMBER)
tv.light(3.8, "a", 32, RED)
tv.goto(4.3, N("r", [64], N("a", [38, 61], N("l1", [8, 32, 34]), N("l3", [38, 39]), N("l4", [61, 63])), B()), dur=0.9,
        into={"l2": "l1"})
tv.outline(5.3, "l1", GREEN); st.say(5.3, "one leaf fewer, and the chain skips it", GREEN); clip.sfx(5.3, "confirm")
tv.rest(6.0)
o.fade(6.2, 0.0, 0.2); op(clip, 6.35, "delete 39")
tv.edge(6.4, "a"); tv.edge(6.5, "l3"); tv.read(6.6, "l3"); tv.light(6.8, "l3", 39)
tv.goto(7.2, N("r", [64], N("a", [38, 61], N("l1", [8, 32, 34]), N("l3", [38]), N("l4", [61, 63])), B()), dur=0.3, sfx="vanish")
tv.outline(7.6, "l3", AMBER); tv.outline(7.8, "l1", GREEN); st.say(7.7, "3 keys on the left: it can lend one", GREEN)
tv.light(8.3, "l1", 34, GREEN)
tv.goto(8.8, N("r", [64], N("a", [38, 61], N("l1", [8, 32]), N("l3", [34, 38]), N("l4", [61, 63])), B()), dur=0.8, check=False)
st.clear(8.8)
tv.goto(10.4, N("r", [64], N("a", [34, 61], N("l1", [8, 32]), N("l3", [34, 38]), N("l4", [61, 63])), B()), dur=0.6,
        key_from={("S", 34): ("K", 34)})
tv.light(11.1, "a", 34, BLUE); tv.unlight(11.1, "l3", 34)
tv.outline(11.1, "l3", GREEN)
tv.edge(11.1, "a", DIM); tv.edge(11.1, "l3", DIM)
st.say(10.9, "< 34 left, 34 and up right", BLUE)
clip.finish(hold=2.0)
