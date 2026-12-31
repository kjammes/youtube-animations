"""06 · Records are stored in arrival order and linked in key order: inserting
id 4 writes at the free space and changes two links.

Article: "Records: stored in arrival order, linked in key order" and the
paragraph before it ("Inserting a row into the middle ... does not shift").
"""
from cindex import *

clip = Clip("06_record_links", "arrival order, key order", number=6)
Y0, H = 0.15, 1.4
SPEC = [("inf", 1.25), ("sup", 1.25), (1, 2.05), (2, 2.05), (3, 2.05), (5, 2.05), (4, 2.05)]
G = 0.22
tot = sum(w for _, w in SPEC) + G * (len(SPEC) - 1)
X, x = {}, -tot / 2
for k, w in SPEC:
    X[k] = x + w / 2
    x += w + G
OWN = {r[0]: r[1] for r in ROWS6}

frame = clip.box(tot + 0.5, H + 0.5, PANEL, LINE, 0.03, x=0, y=Y0, radius=0.12)
frame.show(0.2)
hd = clip.text("one page", -tot / 2 - 0.2, 2.75, 0.3, WHITE, weight="bold"); hd.rise(0.3)
hs = clip.text("records where they were written", -tot / 2 - 0.2 + 9 * clip.ADV * 0.3, 2.75, 0.22, MUTED); hs.rise(0.35)
free = clip.text("free space", X[4], Y0, 0.22, DIM, "center", "medium"); free.show(0.6)

recs = {}
def rec(k, w, t, nxt):
    g = clip.box(w, H, PANEL_HI, MUTED, 0.025, x=X[k], y=Y0, z=Z_TEXT, radius=0.07)
    g.stroke = g.kids[1]
    g.hl = clip.rect(w - 0.05, H - 0.05, RED, z=0.05, parent=g, radius=0.06, follow=False)
    if isinstance(k, int):
        clip.text(str(k), -w / 2 + 0.2, 0.38, 0.32, WHITE, "left", "bold", z=0.1, parent=g)
        clip.text(OWN[k], -w / 2 + 0.2, 0.0, 0.21, WHITE, "left", "medium", z=0.1, parent=g)
    else:
        clip.text(k, 0, 0.2 if k == "inf" else 0, 0.26, MUTED, "center", "bold", z=0.1, parent=g)
    g.nxt = None
    if nxt:
        s = "next → %s" % nxt if isinstance(k, int) else "→ %s" % nxt
        g.nxt = clip.text(s, -w / 2 + 0.2 if isinstance(k, int) else 0, -0.42, 0.2, BLUE, "left" if isinstance(k, int) else "center",
                          "medium", z=0.1, parent=g)
    g.pop(t)
    recs[k] = g
    return g

rec("inf", 1.25, 0.8, "1"); rec("sup", 1.25, 0.9, None)
for i, (k, n) in enumerate(((1, "2"), (2, "3"), (3, "5"), (5, "sup"))):
    rec(k, 2.05, 1.1 + 0.18 * i, n)

def link(a, b, color=BLUE):
    d = abs(X[b] - X[a])
    h = 0.62 + 0.13 * d
    if X[b] > X[a]:
        y = Y0 + H / 2 + 0.05
        return clip.arrow((X[a] + 0.25, y), (X[b] - 0.25, y), (0, h), (0, h), color=color, width=0.035, head=0.15)
    y = Y0 - H / 2 - 0.05
    return clip.arrow((X[a] - 0.25, y), (X[b] + 0.25, y), (0, -h), (0, -h), color=color, width=0.035, head=0.15)

links = {}
for i, (a, b) in enumerate((("inf", 1), (1, 2), (2, 3), (3, 5), (5, "sup"))):
    links[a] = link(a, b)
    links[a].draw(2.3 + 0.2 * i, 0.35)

t = 4.4
clip.steps([
    (0.6, "a page of records, in the order they arrived"),
    (2.2, "each record's header points to the next key"),
    (t, "insert id 4: it goes into the free space"),
    (t + 1.7, "3 now points to 4, and 4 points to 5"),
    (t + 3.6, "no other record moved or changed"),
    (t + 5.2, "following the links gives key order"),
])
free.hide(t, 0.2)
r4 = rec(4, 2.05, t + 0.3, "5")
r4.stroke.tint(t + 0.3, RED, 0.01)
t2 = t + 1.7
links[3].unwind(t2 + 0.1, 0.3)
recs[3].nxt = recs[3].nxt.swap(t2 + 0.3, "next → 4", RED)
l34 = link(3, 4, RED); l34.draw(t2 + 0.4, 0.45)
l45 = link(4, 5, RED); l45.draw(t2 + 0.95, 0.45)
t3 = t + 3.6
for j, k in enumerate((1, 2, 5)):
    clip.sfx(t3 + 0.2, "tick")
    recs[k].stroke.tint(t3 + 0.15 + 0.08 * j, GREEN, 0.2).tint(t3 + 1.2 + 0.08 * j, MUTED, 0.3)
for a in (l34, l45):
    a.tint(t3 + 0.9, BLUE, 0.4)
recs[3].nxt.tint(t3 + 0.9, BLUE, 0.4)
r4.stroke.tint(t3 + 0.9, MUTED, 0.4)
t4 = t + 5.2
order = ["inf", 1, 2, 3, 4, 5, "sup"]
size = 0.34
full = "inf → 1 → 2 → 3 → 4 → 5 → sup"
x = -clip.text_w(full, size) / 2
for i, k in enumerate(order):
    ti = t4 + 0.2 + 0.24 * i
    s = str(k) if i == 0 else "→ " + str(k)
    w = clip.text(s, x, -2.75, size, GREEN if isinstance(k, int) else MUTED, "left", "bold")
    w.rise(ti, 0.12, 0.25)
    clip.sfx(ti, "tick")
    x += clip.text_w(s + " ", size)
    recs[k].hl.tint(ti, GREEN, 0.01); recs[k].hl.fade(ti, 0.12, 0.12); recs[k].hl.fade(ti + 0.3, 0.0, 0.3)
clip.finish(hold=2.0)
