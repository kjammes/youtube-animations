"""02 · The levels under a query: PostgreSQL has shared buffers and the OS page cache, InnoDB with O_DIRECT only its pool.

Article: "Where each page can be" (figure and table).
"""
from cacheview import *

clip = Clip("02_where_a_page_is", "where a page can be", number=2)
engines(clip, 0.15, y=3.3)
YS = [2.25, 0.7, -0.85, -2.4]
W, H = 5.6, 0.95

def stack(cx, rows, t):
    out = []
    for i, (name, sub) in enumerate(rows):
        g = clip.box(W, H, PANEL, LINE, x=cx, y=YS[i], z=Z_PANEL)
        clip.text(name, -W / 2 + 0.25, 0.17, 0.27, WHITE, weight="bold", parent=g, z=0.1)
        clip.text(sub, -W / 2 + 0.25, -0.22, 0.19, MUTED, parent=g, z=0.1)
        g.show(t + 0.1 * i)
        out.append(g)
    return out

LX, RX = L_CX - 0.2, R_CX + 0.35
pg = stack(LX, [("query", "wants page 7"), ("shared buffers", "its own cache, 8 kB pages"),
                ("OS page cache", "the operating system's own"), ("disk", "table and index files")], 0.3)
inn = stack(RX, [("query", "wants page 7"), ("buffer pool", "its own cache, 16 kB pages"),
                 ("OS page cache", "skipped with O_DIRECT"), ("disk", "tablespace files")], 0.4)
clip.sfx(0.3, "appear")
PX = 2.05                                  # where a page tile sits inside a box
def tile(cx, i, t=None):
    p = Page(clip, 7, cx + PX, YS[i], 1.0, 0.6, 0.3)
    if t is not None:
        p.show(t)
    return p
tile(LX, 3, 0.9); tile(RX, 3, 1.0)

def down(cx, i, t, label=None):
    a = clip.arrow((cx - 0.6, YS[i] - H / 2 - 0.04), (cx - 0.6, YS[i + 1] + H / 2 + 0.05), color=WHITE)
    a.draw(t, 0.3)
    l = tag(clip, t + 0.2, label, cx - 0.4, (YS[i] + YS[i + 1]) / 2, RED, 0.2, weight="bold") if label else None
    return a, l

# 1. the database's own cache
t = 1.9
A = [down(LX, 0, t + 0.1), down(RX, 0, t + 0.2)]
for g, d in ((pg[1], 0.45), (inn[1], 0.55)):
    g.kids[1].tint(t + d, WHITE, 0.15)
# 2. miss
t = 3.9
for g in (pg[1], inn[1]):
    g.kids[1].tint(t, RED, 0.15)
A.append(down(LX, 1, t + 0.2, "miss"))
pg[2].kids[1].tint(t + 0.6, WHITE, 0.15)
inn[2].fade(t + 0.3, 0.35, 0.3)
by = clip.arrow((RX - W / 2 - 0.03, YS[1]), (RX - W / 2 - 0.03, YS[3]), (-0.75, 0), (-0.75, 0), color=WHITE)
by.draw(t + 0.5, 0.6)
m2 = tag(clip, t + 0.4, "miss", RX - W / 2 + 0.1, (YS[1] + YS[2]) / 2, RED, 0.2, weight="bold")
# 3. disk
t = 6.0
A.append(down(LX, 2, t + 0.1, "miss"))
pg[2].kids[1].tint(t, RED, 0.15)
pg[1].kids[1].tint(t + 0.3, LINE, 0.3)
inn[1].kids[1].tint(t + 0.3, LINE, 0.3)
p1 = tile(LX, 3); p1.fade(t + 0.7, 1.0, 0.05); p1.flash(t + 0.7, RED, 1.0)
p1.move(t + 0.8, y=YS[2], dur=0.6, ease="inout")
clip.sfx(t + 1.2, "row")
p3 = tile(RX, 3); p3.fade(t + 0.7, 1.0, 0.05); p3.flash(t + 0.7, RED, 1.2)
p3.move(t + 0.8, y=YS[1], dur=1.0, ease="inout")
p2 = tile(LX, 2); p2.fade(t + 1.5, 1.0, 0.05); p2.flash(t + 1.5, RED, 0.9)
p2.move(t + 1.6, y=YS[1], dur=0.6, ease="inout")
clip.sfx(t + 1.7, "row"); clip.sfx(t + 2.1, "row")
pg[2].kids[1].tint(t + 1.6, LINE, 0.3)
# 4. count
t = 8.8
for a, l in A:
    a.fade(t, 0.0, 0.3)
    if l:
        l.fade(t, 0.0, 0.3)
by.fade(t, 0.0, 0.3); m2.fade(t, 0.0, 0.3)
for g, d in ((pg[1], 0.3), (pg[2], 0.45), (inn[1], 0.7)):
    g.kids[1].tint(t + d, GREEN, 0.2)
twice = clip.pill("in memory twice", LX + W / 2, (YS[1] + YS[2]) / 2, 0.22, WHITE, BG, align="right")
twice.pop(t + 0.5)
once = clip.pill("in memory once", RX + W / 2, (YS[0] + YS[1]) / 2, 0.22, WHITE, BG, align="right")
once.pop(t + 0.8)
tag(clip, 11.0, "evicted here? Often still there ↓", LX - W / 2, (YS[1] + YS[2]) / 2, MUTED, 0.17)
tag(clip, 11.2, "evicted here? The next read is a disk read", RX - W / 2, (YS[1] + YS[2]) / 2, MUTED, 0.17)

clip.steps([
    (0.4, "a query wants page 7, which is only on disk so far"),
    (1.9, "a read starts in the database's own cache"),
    (3.9, "a miss: PostgreSQL asks the OS cache, InnoDB goes past it"),
    (6.0, "the page comes up from the disk"),
    (8.8, "PostgreSQL's page now sits in both caches, InnoDB's in one"),
    (11.0, "PostgreSQL gets a second level, InnoDB spends memory once"),
])
clip.finish(hold=2.1)
