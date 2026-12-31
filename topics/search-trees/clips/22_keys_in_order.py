"""22 · Keys that arrive in order: the textbook split leaves half-empty leaves
behind for good; real databases split differently at the right-hand edge.

Article (B+ trees): "Keys that arrive in order" (insert 90, 91, 92 ...).
"""
from animkit import *
from treeview import *

clip = Clip("22_keys_in_order", "keys that arrive in order", number=22)
clip.steps([
    (0.4, "increasing keys, such as an auto-increment id"),
    (2.0, "each insert goes to the rightmost leaf"),
    (4.2, "the textbook split leaves 2 of 3 slots used, for good"),
    (6.6, "real databases split differently at the right-hand edge"),
    (8.6, "the old leaf stays almost full, the new one starts almost empty"),
    (10.6, "in order, every insert hits the same page and pages fill up"),
])
SW, H, GAP = 0.72, 0.8, 0.42
PW = 3 * SW + 0.16

class Row:
    """A chain of leaves that only grows at the right."""
    def __init__(self, y, title, t):
        self.y = y
        clip.text(title, -7.2, y + 0.85, 0.28, WHITE, weight="bold").rise(t)
        self.n = 0
        self.x0 = -7.2 + PW / 2
        self.pages, self.keys = [], {}
    def px(self, i):
        return self.x0 + i * (PW + GAP)
    def page(self, t):
        i = len(self.pages)
        b = clip.box(PW, H, PANEL, LINE, 0.03, x=self.px(i), y=self.y, radius=0.08)
        for j in (1, 2):
            clip.rect(0.015, H * 0.55, LINE, x=-PW / 2 + 0.08 + j * SW, z=0.02, parent=b)
        b.rise(t, dy=0.1, sfx="pop")
        if i:
            clip.arrow((self.px(i - 1) + PW / 2 + 0.03, self.y), (self.px(i) - PW / 2 - 0.03, self.y), color=BLUE, width=0.03, head=0.11).draw(t + 0.15, 0.2, sfx=None)
        self.pages.append(b)
        return i
    def slot(self, i, j):
        return self.px(i) - PW / 2 + 0.08 + SW * (j + 0.5)
    def key(self, t, k, i, j, new=True):
        s = clip.text(str(k), self.slot(i, j), self.y, 0.34, RED if new else WHITE, "center", "bold")
        if new:
            s.rise(t, dy=0.35, dur=0.25, sfx="row")
            s.tint(t + 0.45, WHITE, 0.2)
        else:
            s.show(t)
        self.keys[k] = s
    def move(self, t, k, i, j):
        self.keys[k].move(t, x=self.slot(i, j), dur=0.25, ease="inout")

A = Row(1.35, "textbook split: in the middle", 0.3)
A.page(0.4); A.key(0.6, 80, 0, 0, False); A.key(0.6, 82, 0, 1, False)
A.key(2.1, 90, 0, 2)
t, k = 2.8, 91
for i in range(1, 5):
    A.page(t)                                       # full: split, the last key of the old leaf goes over
    A.move(t + 0.12, k - 1, i, 0)
    A.key(t + 0.2, k, i, 1)
    if i < 4:
        A.key(t + 0.62, k + 1, i, 2)
    k += 2 if i < 4 else 0
    t += 0.95 if i == 1 else 0.85
for i in range(4):
    r = clip.rect(SW - 0.1, H - 0.14, AMBER, x=A.slot(i, 2), y=A.y, z=Z_ROW, radius=0.05)
    r.fade(5.9 + 0.08 * i, 0.10, 0.2)
clip.note(6.0, "a third of the space stays empty", -7.2, A.y - 0.8, 0.24, AMBER)

R = Row(-1.45, "real databases: at the right-hand edge", 6.7)
R.page(6.9); R.key(7.05, 80, 0, 0, False); R.key(7.05, 82, 0, 1, False)
t = 7.5
seq = [90, 91, 92, 93, 94, 95, 96, 97]
R.key(t, 90, 0, 2)
t += 0.45
i, j = 0, 3
for k in seq[1:]:
    if j == 3:
        i, j = R.page(t), 0
        t += 0.1
    R.key(t + 0.1, k, i, j)
    j += 1
    t += 0.36
clip.note(10.8, "pages fill up", -7.2, R.y - 0.8, 0.24, GREEN)
clip.finish(hold=2.4)
