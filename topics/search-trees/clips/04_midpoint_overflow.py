"""04 · Why (lo + hi) >>> 1: the sum can overflow a signed int.

Article (binary search): tip "Why (lo + hi) >>> 1".
"""
from animkit import *
from treeview import *

clip = Clip("04_midpoint_overflow", "why (lo + hi) >>> 1", number=4)
clip.steps([
    (0.5, "two large indexes, both valid ints"),
    (2.4, "their sum is past the largest signed int"),
    (4.6, "it wraps to a negative number, and so does the midpoint"),
    (7.2, "the unsigned shift treats the sum as unsigned"),
    (9.2, "the midpoint is right again"),
])
# number line of a signed int
X0, X1, Y = -6.6, 6.6, 1.35
MAX = 2147483647
def px(v):
    return X0 + (X1 - X0) * v / 4294967295.0
ax = clip.line((X0, Y), (X1, Y), MUTED, 0.03); ax.draw(0.3, 0.6)
def tick(t, v, lab, color, up=True, dy=0.42):
    b = clip.rect(0.035, 0.3, color, x=px(v), y=Y, z=Z_FX)
    b.show(t, 0.2)
    l = clip.text(lab, px(v), Y + (dy if up else -dy), 0.24, color, "center", "bold")
    l.rise(t, sfx="pop")
    return b, l
tick(0.7, 1500000000, "lo = 1,500,000,000", WHITE)
tick(1.2, 2000000000, "hi = 2,000,000,000", WHITE, dy=0.9)
lim = clip.rect(0.04, 1.1, AMBER, x=px(MAX), y=Y - 0.3, z=Z_FX); lim.show(2.4)
ll = clip.text("largest signed int: 2,147,483,647", px(MAX) + 0.18, Y - 0.72, 0.21, AMBER, "left", "medium"); ll.rise(2.4)
over = clip.rect(X1 - px(MAX), 0.3, RED, x=(X1 + px(MAX)) / 2, y=Y, z=Z_ROW); over.fade(2.6, 0.10, 0.3)
tick(3.0, 3500000000, "lo + hi = 3,500,000,000", RED)

def row(y, t, src, val, good, label):
    g = clip.box(12.6, 0.95, PANEL, LINE, 0.025, y=y, radius=0.1)
    clip.text(src, -5.95, 0, 0.32, WHITE, "left", "bold", z=0.1, parent=g)
    v = clip.text(val, 1.9, 0, 0.4, GREEN if good else RED, "right", "heavy", z=0.1, parent=g)
    clip.text(label, 2.35, 0, 0.24, MUTED, "left", "medium", z=0.1, parent=g)
    g.rise(t, sfx="confirm" if good else "error")
    return g
row(-0.95, 4.8, "(lo + hi) / 2", "-397,483,648", False, "not an index at all")
row(-2.25, 7.4, "(lo + hi) >>> 1", "1,750,000,000", True, "halfway between lo and hi")
tick(9.3, 1750000000, "mid", GREEN, up=False)
clip.finish(hold=2.4)
