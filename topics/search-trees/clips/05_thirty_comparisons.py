"""05 · Growth: 1,000 times more values cost only 10 more comparisons.

Article (binary search): "The idea" and the table in "Why databases care".
"""
import math
from animkit import *
from treeview import *

clip = Clip("05_thirty_comparisons", "a billion values, 30 comparisons", number=5)
clip.steps([
    (0.4, "each comparison throws away half of what is left"),
    (2.6, "1,000 values are down to one after 10"),
    (5.0, "1,000 times more values: only 10 more comparisons"),
    (7.2, "a billion values: at most 30"),
    (9.6, "but how expensive is each comparison?"),
])
X0, W = -3.2, 9.0
rows = [(1.55, "1,000", 10, 2.6), (0.0, "1,000,000", 20, 5.0), (-1.55, "1,000,000,000", 30, 7.2)]
h1 = clip.text("values", X0 - 0.45, 2.55, 0.22, MUTED, "right", "medium"); h1.show(0.3)
h2 = clip.text("worst-case comparisons", X0, 2.55, 0.22, MUTED, "left", "medium"); h2.show(0.3)

# the opening: one bar that halves in place
bar = clip.rect(W, 0.5, WHITE, x=X0, y=0.0, z=Z_FX + 0.2, anchor="left", radius=0.0)
bar.fade(0.4, 1.0, 0.3)
f = 1.0
for k in range(5):
    f /= 2
    bar.scale_x(0.95 + 0.27 * k, f, 0.2, "inout")
    clip.sfx(0.95 + 0.27 * k, "tick")
bar.fade(2.4, 0.0, 0.2)

SEG = W / 30
for y, lab, n, t in rows:
    l = clip.text(lab, X0 - 0.45, y, 0.36, WHITE, "right", "bold")
    l.rise(t, sfx="pop")
    dt = 1.1 / n
    for i in range(n):
        s = clip.rect(SEG - 0.06, 0.5, RED if i >= n - 10 else MUTED, x=X0 + SEG * (i + 0.5), y=y, z=Z_ROW, radius=0.04)
        s.fade(t + 0.25 + i * dt, 1.0, 0.1)
        if i % 2 == 0:
            clip.sfx(t + 0.25 + i * dt, "tick", 0.6)
    num = clip.text(str(n), X0 + SEG * n + 0.2, y, 0.44, WHITE, "left", "heavy")
    num.pop(t + 1.4, sfx="pop")
clip.finish(hold=2.2)
