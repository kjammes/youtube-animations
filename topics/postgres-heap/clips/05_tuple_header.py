"""05 · Every tuple is a version: a ~23 B header (xmin, xmax, t_ctid, …)
in front of the row data.

Article: "Every tuple is a version".
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("05_tuple_header", "every tuple is a version", number=5)

S = 0.28
segs = [  # key, text, width (chars), header?
    ("xmin", "750", 5, True), ("xmax", "0", 5, True), ("t_ctid", "(0,2)", 7, True), ("etc", "…", 4, True),
    ("id", "2", 4, False), ("owner", "'invincible'", 13, False), ("balance", "200", 6, False)]
cw = clip.ADV * S
H = 0.78
widths = [n * cw + 0.3 for _, _, n, _ in segs]
total = sum(widths) + 0.25
X0 = -total / 2
Y = 0.9

def build(y, values, t, color_new=None):
    xs, items = [], {}
    x = X0
    for (k, _, n, hd), w, v in zip(segs, widths, values):
        if k == "id":
            x += 0.25
        b = clip.box(w - 0.06, H, PANEL_HI if hd else PANEL, RED if hd else MUTED, 0.03, x=x + w / 2, y=y, z=Z_TEXT, radius=0.07)
        tx = clip.text(v, 0, 0, S, WHITE, "center", "bold" if hd else "medium", z=0.1, parent=b)
        b.txt = tx
        items[k] = b
        xs.append(x + w / 2)
        x += w
    return items, xs

items, xs = build(Y, [v for _, v, _, _ in segs], 0)
# entrance: the row data first, then the header slides in from the left
for k in ("id", "owner", "balance"):
    items[k].rise(0.4, 0.2)
for j, k in enumerate(("xmin", "xmax", "t_ctid", "etc")):
    items[k].obj.location.x -= 0.6
    items[k].fade(1.4 + 0.1 * j, 1.0, 0.3)
    items[k].move(1.4 + 0.1 * j, x=xs[j], dur=0.45)
hx1 = xs[3] + widths[3] / 2
dx0 = xs[4] - widths[4] / 2
for j, (k, _, _, hd) in enumerate(segs):
    if k != "etc":
        fl = clip.text(k, xs[j], Y + H / 2 + 0.2, 0.19, RED if hd else MUTED, "center", "medium")
        fl.show(1.6 + 0.05 * j)
b1 = clip.bracket(X0, hx1 - 0.06, Y + H / 2 + 0.55, "tuple header  ~23 B", RED, up=True, size=0.22)
b2 = clip.bracket(dx0, X0 + total - 0.06, Y + H / 2 + 0.55, "row data", MUTED, up=True, size=0.22)
b1.show(2.0); b2.show(2.1)
title = clip.text("tuple (0,2)", X0, Y + H / 2 + 1.4, 0.26, WHITE, weight="bold")
title.rise(0.4)

clip.steps([
    (2.3, "xmin: the transaction that created this tuple"),
    (3.7, "xmax: the transaction that deleted or replaced it (0 = none)"),
    (5.1, "t_ctid: where the newer version is (itself, if newest)"),
    (6.7, "UPDATE writes a new tuple and links the old one to it"),
    (9.3, "a tuple is one version of a row: MVCC"),
])
callouts = {"xmin": "created by transaction 750", "xmax": "deleted or replaced by: nobody (0)",
            "t_ctid": "newest version: itself"}
depth = {"xmin": 1.45, "xmax": 1.0, "t_ctid": 0.55}
co = []
for k, tt in (("xmin", 2.35), ("xmax", 3.75), ("t_ctid", 5.15)):
    x = xs[[s_[0] for s_ in segs].index(k)]
    yb = Y - H / 2 - depth[k]
    ln = clip.line((x, Y - H / 2 - 0.05), (x, yb), RED, 0.025)
    ln.draw(tt, 0.25)
    dot = clip.disc(0.05, RED, x=x, y=yb)
    dot.show(tt + 0.2, 0.1)
    a = clip.text(callouts[k], x + 0.15, yb, 0.21, WHITE, "left", "medium")
    a.rise(tt + 0.15)
    items[k].kids[0].tint(tt, "#3a1a20", 0.3)
    co += [ln, dot, a]

# the update
t = 6.7
for c in co:
    c.fade(t, 0.0, 0.3)
items["xmax"].txt = items["xmax"].txt.swap(t + 0.2, "751", RED)
items["t_ctid"].txt = items["t_ctid"].txt.swap(t + 0.45, "(0,4)", RED)
Y2 = -2.15
new, xs2 = build(Y2, ["751", "0", "(0,4)", "…", "2", "'invincible'", "250"], t)
for j, k in enumerate([s[0] for s in segs]):
    new[k].rise(t + 0.8 + 0.04 * j, 0.25)
new["xmin"].txt.tint(t + 0.8, RED, 0.01)
new["balance"].txt.tint(t + 0.8, RED, 0.01)
nt = clip.text("tuple (0,4)", X0, Y2 - H / 2 - 0.4, 0.24, WHITE, weight="bold")
nt.rise(t + 1.0)
xc = xs[2]
link = clip.arrow((xc, Y - H / 2 - 0.06), (xs2[2], Y2 + H / 2 + 0.08), (0, -0.6), (0, 0.6), color=RED)
link.draw(t + 1.3, 0.5)
clip.note(t + 1.6, "t_ctid points at the new version", xc + 0.2, (Y + Y2) / 2, 0.2, RED)
old = clip.text("old version", X0 + total + 0.1, Y, 0.2, AMBER, "left", "bold")
cur = clip.text("current", X0 + total + 0.1, Y2, 0.2, GREEN, "left", "bold")
old.rise(t + 1.7); cur.rise(t + 1.8)

clip.finish(hold=2.0)
