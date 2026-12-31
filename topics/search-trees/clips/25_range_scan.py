"""25 · A range scan: down the tree once, then sideways along the leaves.

Article (B+ trees): "Range scans": scan 20 to 60 on the starting tree.
"""
from animkit import *
from treeview import *

clip = Clip("25_range_scan", "range scans walk the leaves", number=25)
sql = clip.sql(0.7, "SELECT * FROM orders WHERE id BETWEEN 20 AND 60;", prompt="sql>")
tv = TreeView(clip, bplus(), plus=True, k=1.08, ys=(1.75, 0.15, -1.45)); tv.show(0.2)
cnt = Counter(clip, 1.0, y=2.35)
st = Status(clip, y=-2.65)
t = sql.t_done + 0.2
clip.steps([
    (0.5, "one table, one B+ tree on id"),
    (t, "search down to the leaf where 20 would be"),
    (t + 2.3, "nothing here is 20 or more: follow the next pointer"),
    (t + 3.9, "read keys in order, leaf after leaf"),
    (t + 6.3, "61 is past the end: stop"),
    (t + 8.0, "cost: the height of the tree plus the leaves in the range"),
])
tv.read(t + 0.1, "r"); cnt.set(t + 0.2, 1); tv.edge(t + 0.6, "a")
tv.read(t + 0.8, "a"); cnt.set(t + 0.9, 2); tv.edge(t + 1.3, "l1")
tv.read(t + 1.5, "l1"); cnt.set(t + 1.6, 3)
tv.light(t + 2.0, "l1", 8, MUTED, hold=0.5); tv.light(t + 2.2, "l1", 10, MUTED, hold=0.5)
links = {(k[0], k[1]): a for k, a in tv.links.items()}
def hop(tt, a, b, n):
    links[a, b].tint(tt, RED, 0.15)
    tv.read(tt + 0.25, b)
    cnt.set(tt + 0.3, n)
hop(t + 3.0, "l1", "l2", 4)
tv.light(t + 4.0, "l2", 32, GREEN); clip.sfx(t + 4.0, "tick")
tv.light(t + 4.3, "l2", 34, GREEN); clip.sfx(t + 4.3, "tick")
hop(t + 4.7, "l2", "l3", 5)
tv.light(t + 5.2, "l3", 38, GREEN); clip.sfx(t + 5.2, "tick")
tv.light(t + 5.5, "l3", 39, GREEN); clip.sfx(t + 5.5, "tick")
hop(t + 5.9, "l3", "l4", 6)
tv.light(t + 6.4, "l4", 61, AMBER); st.say(t + 6.4, "61 > 60", AMBER)
st.say(t + 8.0, "3 levels down + 3 leaves along: 6 reads, none of them twice", GREEN)
clip.finish(hold=2.2)
