"""26 · The same range in a plain B-tree: up and down the levels, reading
internal nodes again and again.

Article (B+ trees): "Range scans" (the in-order walk).
"""
from animkit import *
from treeview import *

clip = Clip("26_btree_range_walk", "the same range in a B-tree", number=26)
tv = TreeView(clip, btree(), k=1.25); tv.show(0.2)
cnt = Counter(clip, 0.9, label="node visits")
st = Status(clip)
op(clip, 0.8, "20 to 60")
clip.steps([
    (0.5, "a plain B-tree: matching keys sit on every level"),
    (2.2, "down to the first leaf: nothing in the range"),
    (3.9, "climb back up for 32, down for 34"),
    (6.0, "up again for 38, down again for 39"),
    (8.2, "61 is past the end: stop"),
    (9.6, "the parent was visited 3 times, and disk reads jump around"),
])
token = clip.outline(tv.W + 0.18, tv.H + 0.18, RED, 0.05, x=tv.pos["r"][0], y=tv.pos["r"][1], z=Z_FX, radius=0.12)
token.fade(1.7, 1.0, 0.2)
clip.sfx(1.7, "tick"); cnt.set(1.7, 1)
visits = {"a": 0}
def go(t, name, n):
    x, y = tv.pos[name]
    token.move(t, x=x, y=y, dur=0.4, ease="inout")
    clip.sfx(t + 0.3, "tick")
    cnt.set(t + 0.3, n)
    if name == "a":
        visits["a"] += 1
        d = clip.disc(0.13, RED, x=x - tv.W / 2 - 0.3 - 0.34 * (visits["a"] - 1), y=y, z=Z_FX)
        d.pop(t + 0.4, 0.3, sfx=None)
def hit(t, node, k):
    tv.light(t, node, k, GREEN); clip.sfx(t, "tick")
go(2.3, "a", 2); go(3.0, "l1", 3)
tv.light(3.5, "l1", 8, MUTED, hold=0.3); tv.light(3.5, "l1", 10, MUTED, hold=0.3)
go(4.1, "a", 4); hit(4.6, "a", 32)
go(5.0, "l2", 5); hit(5.5, "l2", 34)
go(6.1, "a", 6); hit(6.6, "a", 38)
go(7.1, "l3", 7); hit(7.6, "l3", 39)
tv.light(8.3, "l3", 61, AMBER); st.say(8.3, "61 > 60", AMBER)
tv.outline(9.7, "a", AMBER)
ax, ay = tv.pos["a"]
v = clip.text("3 visits", ax - tv.W / 2 - 0.17, ay + 0.42, 0.24, AMBER, "right", "bold"); v.rise(9.8, sfx="note")
st.say(9.9, "a B+ tree reads each leaf once and never climbs back up", WHITE)
clip.finish(hold=2.4)
