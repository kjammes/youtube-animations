"""01 · A page read is not one thing: a hit in memory, or a miss that has to go to the file system.

Article: "What a page read costs".
"""
from cacheview import *

clip = Clip("01_page_read", "a page read is not one thing", number=1)
X = -3.1
fr = FrameRow(clip, X, 1.45, w=1.52, h=1.0, gap=0.16, size=0.36, usage=False)
for i, n in enumerate([4, 2, 7, 12, 5, 10]):
    fr.fill(i, n)
disk = PageRow(clip, X, -2.45, w=0.72, h=0.62, gap=0.107, size=0.26, title="on disk", note="table and index files", hot=(),
               tsize=0.24)
tag(clip, 0.35, "frames in memory", X + 0.02, 2.4, WHITE, 0.24, weight="bold")
tag(clip, 0.5, "PostgreSQL: shared buffers · InnoDB: buffer pool", fr.x1 - 0.02, 2.4, MUTED, 0.2, "right")
fr.show(0.2)
disk.show(0.5)

q = clip.box(2.1, 1.0, PANEL, LINE, x=-5.95, y=1.45, z=Z_PANEL)
clip.text("query", 0, 0.24, 0.2, MUTED, "center", "medium", parent=q, z=0.1)
want = clip.text("wants page 2", 0, -0.16, 0.22, WHITE, "center", "bold", parent=q, z=0.1)
q.show(0.3)

# hit
t = 1.9
fr.page[1].flash(t + 0.4, GREEN, hold=1.6)
hit = clip.pill("hit", X, 0.45, 0.24, GREEN, BG, align="left")
hit.pop(t + 0.5, sfx="confirm")
h1 = tag(clip, t + 0.65, "a hash table lookup and a copy of a few bytes", X + hit.w + 0.2, 0.45, WHITE, 0.22)

# miss
t = 4.4
want.swap(t, "wants page 9")
hit.fade(t, 0.0, 0.25)
h1.fade(t, 0.0, 0.25)
for i in range(6):
    clip.sfx(t + 0.4 + 0.12 * i, "tick")
    fr.tint_box(t + 0.4 + 0.12 * i, i, WHITE, 0.08)
    fr.tint_box(t + 0.6 + 0.12 * i, i, LINE, 0.2)
miss = clip.pill("miss", X, 0.45, 0.24, RED, BG, align="left")
miss.pop(t + 1.25, sfx="error")
h2 = tag(clip, t + 1.4, "ask the file system for the page", X + miss.w + 0.2, 0.45, WHITE, 0.22)

t = 6.8
p = disk.copy(t + 0.1, 9, fr.tw, fr.th, 0.36, hot=False)
clip.sfx(t + 0.2, "whoosh")
p.move(t + 0.3, y=-0.75, dur=1.7, ease="inout")
p.move(t + 0.3, x=X + 4.95, dur=1.7, ease="inout")
h2 = h2.swap(t + 0.2, "quick or very slow, depending on what is underneath", WHITE)

# no frame free
t = 9.4
tag(clip, t + 0.2, "every frame is taken", X + 6.15, -0.75, RED, 0.24, weight="bold", sfx="error")
for i in range(6):
    fr.tint_box(t + 0.2 + 0.03 * i, i, RED, 0.2)
t = 11.0
for k, i in enumerate((0, 3, 1, 5, 2, 4)):
    ti = t + 0.22 * k
    clip.sfx(ti, "tick")
    fr.page[i].flash(ti, RED, hold=0.08, dur=0.06, back=0.15)

clip.steps([
    (0.3, "both databases keep an area of memory just for pages"),
    (1.9, "page 2 is in a frame: that is a hit, and it is cheap"),
    (4.4, "page 9 is in no frame: a miss"),
    (6.8, "now the database has to get it from the file system"),
    (9.4, "it needs a frame, and all of them hold a page"),
    (11.0, "so which page has to go? The two databases differ here"),
])
clip.finish(hold=1.9)
