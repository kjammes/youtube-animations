"""17 · Fan-out: ~500 children per node, so 4 levels reach 62 billion keys.
Same number of comparisons, 4 disk reads instead of 36.

Article (B-trees): "Fan-out is the whole point" (table and last paragraph).
"""
from animkit import *
from treeview import *

clip = Clip("17_fan_out", "fan-out is the whole point", number=17)
clip.steps([
    (0.4, "a 16 kB page fits several hundred children: call it 500"),
    (2.4, "every level multiplies the reach by 500"),
    (5.6, "62 billion keys, four levels down"),
    (7.4, "still about 36 comparisons, but 4 disk reads, not 36"),
    (9.8, "the top levels stay cached: usually 1 or 2 reads"),
])
ys = [2.0, 0.85, -0.3, -1.45]
labs = ["about 500", "about 250,000", "about 125 million", "about 62 billion"]
widths = [0.9, 2.4, 4.6, 6.8]
CX = -3.4
bars = []
h = clip.text("keys reachable", 0.55, 2.7, 0.2, MUTED, weight="medium"); h.show(0.9)
for i, (y, lab, w) in enumerate(zip(ys, labs, widths)):
    t = 0.8 if i == 0 else 2.5 + 1.0 * (i - 1)
    b = clip.box(w, 0.62, PANEL, MUTED, 0.03, x=CX, y=y, radius=0.07)
    n = max(2, int(w / 0.3))
    for j in range(1, n):
        clip.rect(0.02, 0.36, LINE, x=-w / 2 + j * w / n, y=0, z=0.05, parent=b)
    if i:
        pw = widths[i - 1]
        for sx in (-1, 1):
            clip.line((CX + sx * pw / 2, ys[i - 1] - 0.31), (CX + sx * w / 2, y + 0.31), DIM, 0.025).draw(t, 0.4)
        x5 = clip.text("× 500", CX, (ys[i - 1] + y) / 2, 0.22, RED, "center", "bold"); x5.pop(t + 0.1, sfx=None)
    b.rise(t + 0.15, sfx="pop")
    l = clip.text(lab, 0.55, y, 0.32, WHITE, "left", "bold"); l.rise(t + 0.35)
    bars.append((b, l))
bars[3][1].tint(5.6, GREEN, 0.3); clip.sfx(5.6, "confirm")

# comparison panel
def meter(y, t, name, reads, color):
    clip.text(name, 4.55, y + 0.42, 0.2, MUTED, weight="medium").rise(t)
    num = clip.text(str(reads), 4.55, y, 0.5, color, "left", "heavy"); num.pop(t + 0.2)
    clip.text("disk reads", 5.35, y - 0.03, 0.22, WHITE, weight="medium").rise(t + 0.25)
    return num
clip.text("36 comparisons either way", 4.55, 1.75, 0.2, WHITE, weight="medium").rise(7.5)
meter(0.65, 7.7, "binary search", 36, RED)
b4 = meter(-0.75, 8.4, "B-tree, 4 levels", 4, GREEN)
for i in (0, 1):
    bars[i][0].kids[0].tint(9.9 + 0.15 * i, GREEN, 0.3)
    bars[i][0].kids[1].tint(9.9 + 0.15 * i, GREEN, 0.3)
    p = clip.pill("in memory", -6.35, ys[i], 0.18, GREEN, BG); p.pop(10.0 + 0.15 * i)
clip.finish(hold=2.4)
