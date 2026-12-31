"""13 · Borrow through the parent: 80 comes down, 74 goes up.

Article (B-trees): "Deleting and merging": delete 82 on the starting tree, and
the before / after figure.
"""
from animkit import *
from treeview import *

clip = Clip("13_borrow", "borrow through the parent", number=13)
A = lambda: N("a", [32, 38], N("l1", [8, 10]), N("l2", [34]), N("l3", [39, 61, 63]))
tv = TreeView(clip, btree(), k=1.25); tv.show(0.2)
st = Status(clip)
op(clip, 0.9, "delete 82")
clip.steps([
    (0.5, "82 is the only key in its leaf"),
    (2.2, "the leaf is empty: below the minimum of 1"),
    (4.0, "its neighbour has keys to spare"),
    (5.8, "74 can't move straight across: right of 80 is only > 80"),
    (8.0, "so 80 comes down, and 74 goes up in its place"),
    (10.2, "every key is still in order"),
])
for t, n in ((1.2, "r"), (1.5, "b"), (1.8, "l5")):
    tv.read(t, n)
tv.edge(1.4, "b"); tv.edge(1.7, "l5")
tv.light(1.95, "l5", 82)
tv.goto(2.4, N("r", [64], A(), N("b", [80], N("l4", [67, 69, 74]), N("l5", []))), dur=0.4, sfx="vanish")
tv.outline(2.9, "l5", AMBER); st.say(2.9, "0 keys: too empty", AMBER)
tv.read(4.1, "l4", GREEN); st.say(4.2, "3 keys: it can lend one", GREEN)
tv.light(4.9, "l4", 74, GREEN)
x4, y4 = tv.pos["l4"]; x5, y5 = tv.pos["l5"]
a = clip.arrow((x4 + 0.55, y4 - tv.H / 2 - 0.03), (x5 - 0.2, y5 - tv.H / 2 - 0.03), (0.1, -0.45), (-0.1, -0.45), color=RED, width=0.035)
st.clear(5.7)
a.draw(5.9, 0.45)
x = clip.text("×", (x4 + x5) / 2 + 0.15, y4 - tv.H / 2 - 0.72, 0.5, RED, "center", "heavy"); x.pop(6.5, sfx="error")
a.fade(7.7, 0.0, 0.25); x.fade(7.7, 0.0, 0.25)
tv.light(7.8, "b", 80, RED)
tv.goto(8.3, N("r", [64], A(), N("b", [74], N("l4", [67, 69]), N("l5", [80]))), dur=1.0)
tv.unlight(9.9, "b", 74); tv.unlight(9.9, "l5", 80)
tv.rest(9.9)
tv.outline(10.3, "l4", GREEN); tv.outline(10.3, "l5", GREEN); clip.sfx(10.3, "confirm")
st.say(10.3, "67, 69  <  74  <  80", GREEN)
clip.finish(hold=2.4)
