"""11 · MVCC: two versions of id 2 sit in the heap; each reader's snapshot
decides which one it sees.

Article: "Every tuple is a version" (snapshot + visibility) and "Update"
("Older transactions still see balance 200 at (0,2) ...").
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("11_mvcc_snapshots", "MVCC: who sees which version", number=11)

cols = [("lp", 2, "right"), ("xmin", 4, "right"), ("xmax", 4, "right"), ("t_ctid", 6, "left"),
        ("owner", 10, "left"), ("balance", 7, "right")]
W = sum(n * clip.ADV * 0.26 + 2 * 0.17 for _, n, _ in cols)     # Table's own width formula
T = Table(clip, -W / 2, 2.35, cols, capacity=2, title="heap page 0", note="two versions of id 2")
T.add(2, [2, 750, 751, "(0,4)", "invincible", 200], colors=[MUTED] * 6)
T.add(4, [4, 751, 0, "(0,4)", "invincible", 250])
T.show(0.2)

# timeline
TY = 0.05
axis = clip.line((-6.6, TY), (6.6, TY), LINE, 0.03)
axis.draw(0.7, 0.6)
marks = [(-4.6, "750 commits", WHITE), (-1.55, "A takes its snapshot", BLUE), (1.55, "751 commits (the UPDATE)", RED),
         (4.6, "B takes its snapshot", GREEN)]
for i, (x, lab, col) in enumerate(marks):
    d = clip.disc(0.11, col, x=x, y=TY, z=Z_FX)
    d.pop(1.0 + 0.35 * i)
    l = clip.text(lab, x, TY - 0.42, 0.19, col, "center", "medium")
    l.rise(1.1 + 0.35 * i)
tl = clip.text("time →", 6.6, TY + 0.32, 0.18, MUTED, "right")
tl.show(1.0)

def card(cx, title, sub, accent, lines, result, t):
    w, h = 7.15, 2.35
    g = clip.box(w, h, PANEL, accent, 0.03, x=cx, y=-2.05, radius=0.1)
    clip.text(title, -w / 2 + 0.3, h / 2 - 0.35, 0.24, accent, "left", "bold", z=0.1, parent=g)
    clip.text(sub, -w / 2 + 0.3, h / 2 - 0.72, 0.18, MUTED, "left", "regular", z=0.1, parent=g)
    g.show(t)
    out = []
    for j, (body, verdict, ok) in enumerate(lines):
        y = h / 2 - 1.18 - 0.42 * j
        tx = clip.text(body, -w / 2 + 0.3, y, 0.19, WHITE, "left", "medium", z=0.1, parent=g)
        tx.hide(t, 0.01)
        p = clip.pill(verdict, w / 2 - 0.3, y, 0.17, GREEN if ok else PANEL_HI, BG if ok else DIM, z=0.1, parent=g, align="right")
        p.hide(t, 0.01)
        out.append((tx, p))
    res = clip.text(result, -w / 2 + 0.3, -h / 2 + 0.3, 0.22, accent, "left", "bold", z=0.1, parent=g)
    res.hide(t, 0.01)
    return g, out, res

t = 2.6
cA, lA, rA = card(-3.68, "transaction A", "750 committed, 751 not yet", BLUE,
                  [("(0,2)  xmin 750 ✓   xmax 751: not in my snapshot", "visible", True),
                   ("(0,4)  xmin 751: not in my snapshot", "invisible", False)], "A reads balance = 200", t)
cB, lB, rB = card(3.68, "transaction B", "750 and 751 committed", GREEN,
                  [("(0,2)  xmin 750 ✓   xmax 751 ✓", "invisible", False),
                   ("(0,4)  xmin 751 ✓   xmax 0", "visible", True)], "B reads balance = 250", t + 0.15)

clip.steps([
    (0.6, "each tuple records xmin and xmax; each reader has a snapshot"),
    (3.3, "visible = xmin committed in my snapshot, and xmax not"),
    (4.0, "A's snapshot is from before 751 committed"),
    (6.6, "B's snapshot is from after"),
    (9.2, "same heap, different snapshots, different answers"),
])

def check(lines, res, keys, t, color):
    for (tx, p), k in zip(lines, keys):
        T.flash(t, k, color, 0.09, hold=0.5)
        tx.rise(t + 0.05, 0.1, 0.3)
        p.pop(t + 0.45, 0.35)
        t += 1.0
    res.rise(t, 0.12)
    return t

tA = check(lA, rA, [2, 4], 4.1, BLUE)
tB = check(lB, rB, [2, 4], 6.7, GREEN)
T.rows[2]["cells"][5].tint(tA, BLUE, 0.3)
T.rows[4]["cells"][5].tint(tB, GREEN, 0.3)

clip.finish(hold=2.0)
