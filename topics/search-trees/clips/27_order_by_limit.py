"""27 · ORDER BY on an indexed column: the leaves are already sorted.

Article (B+ trees): tip "Why ORDER BY on an indexed column is cheap".
"""
from animkit import *
from treeview import *

clip = Clip("27_order_by_limit", "ORDER BY without a sort", number=27)
sql = clip.sql(0.6, "SELECT * FROM orders ORDER BY id LIMIT 10;", prompt="sql>")
tv = TreeView(clip, bplus(), plus=True, k=1.08, ys=(1.75, 0.35, -1.05)); tv.show(0.2)
t = sql.t_done + 0.2
cnt = Counter(clip, 1.0, label="rows", y=2.35)
clip.steps([
    (0.5, "the leaf chain is already in id order"),
    (t, "go down to the first leaf"),
    (t + 1.7, "walk right, and rows come out sorted"),
    (t + 4.6, "ten rows: LIMIT 10 just stops here"),
    (t + 6.6, "no sort step, and the last leaves are never read"),
])
for tt, n in ((t + 0.1, "r"), (t + 0.5, "a"), (t + 0.9, "l1")):
    tv.read(tt, n)
tv.edge(t + 0.4, "a"); tv.edge(t + 0.8, "l1")
links = {(k[0], k[1]): a for k, a in tv.links.items()}
leaves = [n for n in tv.root.walk() if not n.kids]
tt, n = t + 1.8, 0
for i, l in enumerate(leaves):
    if n == 10:
        break
    if i:
        links[leaves[i - 1].name, l.name].tint(tt - 0.1, RED, 0.12)
        tv.read(tt, l.name)
    for k in l.keys:
        n += 1
        tv.light(tt + 0.05, l.name, k, GREEN)
        g = tv.key(l.name, k)
        x = -5.4 + (n - 1) * 1.2
        s = clip.text(str(k), g.x, g.y, 0.36, GREEN, "center", "bold", z=Z_FX)
        s.fade(tt + 0.08, 1.0, 0.1)
        s.move(tt + 0.08, x=x, y=-2.63, dur=0.45, ease="inout")
        clip.sfx(tt + 0.05, "tick")
        cnt.set(tt + 0.1, n)
        tt += 0.27
res = clip.text("result", -7.3, -2.55, 0.22, MUTED, weight="medium"); res.show(t + 1.7)
stop = clip.pill("LIMIT 10", tv.pos["l5"][0], tv.pos["l5"][1] - 0.68, 0.22, RED, BG); stop.pop(t + 4.7, sfx="confirm")
for nme in ("l6", "l7"):
    tv.nodes[nme].fade(t + 6.6, 0.35, 0.4)
clip.finish(hold=2.6)
