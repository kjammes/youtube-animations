"""18 · Deletes empty a page: merge at once, merge after purge, or never merge.

Article: "The B+ trees underneath" (Removing an entry, Merging pages;
"Neither rebalances the way the textbook does").
"""
from animkit import *
from sideview import *

clip = Clip("18_merging", "B+ trees · when pages merge", number=18)
PANELS = [(-4.98, "textbook B+ tree", "removes at once"), (0.0, "PostgreSQL", "entries wait for VACUUM"),
          (4.98, "InnoDB", "delete-marked until purge")]
A, B = [10, 11, 12], [20, 21, 22, 23, 24]
TOP, PW = 1.85, 1.75
t = 1.6
clip.steps([
    (0.6, "two neighbouring leaf pages. Now delete 21 and 23."),
    (t + 0.4, "the textbook removes them at once. Below half full: merge."),
    (t + 2.7, "InnoDB waits for purge, then merges below MERGE_THRESHOLD, 50%"),
    (t + 5.2, "PostgreSQL waits for VACUUM, and never merges two pages"),
    (t + 7.1, "it removes a page only once it is completely empty"),
])


class Leafs:
    def __init__(self, cx, name, sub, t0):
        g = clip.box(4.75, 5.85, PANEL, LINE, 0.025, x=cx, y=0.05, z=Z_PANEL - 0.2, radius=0.12)
        g.show(t0)
        clip.text(name, cx - 2.12, 2.65, 0.27, WHITE, weight="bold").rise(t0 + 0.1)
        clip.text(sub, cx - 2.12, 2.27, 0.19, MUTED).rise(t0 + 0.15)
        self.cx = cx
        self.a = PageBox(clip, cx - 1.05, TOP, PW, 8, ch=0.34, gap=0.05, pad=0.12).show(t0 + 0.2)
        self.b = PageBox(clip, cx + 1.05, TOP, PW, 8, ch=0.34, gap=0.05, pad=0.12).show(t0 + 0.25)
        self.c = {}
        for p, keys in ((self.a, A), (self.b, B)):
            for s, k in enumerate(keys):
                x, y = p.slot(s)
                self.c[k] = Chip(clip, p.cw, p.ch, str(k), x, y, size=0.2)
                self.c[k].show(t0 + 0.3 + 0.04 * s)
            my = TOP - p.h / 2
            p.half = [clip.rect(0.12, 0.02, AMBER, x=p.cx - PW / 2 + 0.16 + d * 0.205, y=my, z=Z_PANEL + 0.1) for d in range(8)]
            for d in p.half:
                d.fade(t0 + 0.5, 0.9, 0.2)
        clip.text("half", cx, TOP - self.b.h / 2, 0.17, AMBER, "center", "bold").show(t0 + 0.5)

    def mark(self, keys, t1):
        for k in keys:
            self.c[k].outline(t1, AMBER, text=True)

    def gone(self, keys, left, t1):
        """Remove keys; the ones left close the gaps."""
        for k in keys:
            self.c[k].hide(t1, 0.25)
        for s, k in enumerate(left):
            place(self.c[k], self.b, s, t1 + 0.3, 0.3)
        clip.sfx(t1, "vanish")

    def drop_b(self, t1):
        """The right page leaves the tree."""
        self.b.edge.tint(t1, LINE, 0.3)
        self.b.g.fade(t1, 0.25, 0.4)
        for d in self.b.half:
            d.fade(t1, 0.0, 0.3)

    def merge(self, keys, t1):
        self.b.edge.tint(t1, RED, 0.2)
        for s, k in enumerate(keys):
            place(self.c[k], self.a, 3 + s, t1 + 0.3 + 0.05 * s, 0.5)
            self.c[k].outline(t1 + 0.2, RED)
        self.drop_b(t1 + 0.75)
        clip.sfx(t1 + 0.3, "whoosh")


txt, pg, ino = (Leafs(cx, n, s, 0.25 + 0.1 * i) for i, (cx, n, s) in enumerate(PANELS))
LEFT = [20, 22, 24]
# delete 21 and 23
clip.sfx(t, "mark")
for p in (txt, pg, ino):
    for k in (21, 23):
        p.c[k].solid(t, RED, 0.15)
txt.gone((21, 23), LEFT, t + 0.6)
for p in (pg, ino):
    for k in (21, 23):
        p.c[k].plain(t + 0.6, edge=AMBER, color=AMBER)
txt.merge(LEFT, t + 1.4)
R1 = clip.pill("merged at once", txt.cx, -2.35, 0.2, PANEL_HI, WHITE)
R1.pop(t + 2.2)

u = t + 2.7
pu = clip.pill("purge", ino.cx + 1.05, -1.78, 0.19, GREEN, BG)
pu.pop(u + 0.2)
ino.gone((21, 23), LEFT, u + 0.6)
ino.merge(LEFT, u + 1.4)
pu.hide(u + 1.6)
R3 = clip.pill("merged below 50%", ino.cx, -2.35, 0.2, PANEL_HI, WHITE)
R3.pop(u + 2.1)

v = t + 5.2
va = clip.pill("VACUUM", pg.cx + 1.05, -1.78, 0.19, GREEN, BG)
va.pop(v + 0.2)
pg.gone((21, 23), LEFT, v + 0.5)
no = clip.pill("below half, no merge", pg.cx, -2.35, 0.2, PANEL_HI, RED)
no.pop(v + 1.2, sfx="error")

w = t + 7.1
va.hide(w, 0.2)
for s, k in enumerate(LEFT):
    pg.c[k].plain(w + 0.2 + 0.12 * s, edge=AMBER, color=AMBER)
    clip.sfx(w + 0.2 + 0.12 * s, "tick")
vb = clip.pill("VACUUM", pg.cx + 1.05, -1.78, 0.19, GREEN, BG)
vb.pop(w + 0.9)
pg.gone(LEFT, [], w + 1.2)
pg.drop_b(w + 1.7)
no.hide(w + 1.5, 0.2)
R2 = clip.pill("empty page removed", pg.cx, -2.35, 0.2, PANEL_HI, WHITE)
R2.pop(w + 1.9)
clip.finish(hold=2.2)
