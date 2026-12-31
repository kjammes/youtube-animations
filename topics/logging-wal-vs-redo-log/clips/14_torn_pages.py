"""14 · Torn pages: a page write cut in half, repaired from a full page image or from the doublewrite buffer.

Article: "Torn pages" and its figure.
"""
from animkit import *
from dbviews import engines, L_X0, R_X0
from logview import *

clip = Clip("14_torn_pages", "torn pages", number=14)
engines(clip, 0.15, sub_left="full page images", sub_right="the doublewrite buffer")
t1, t2, t3, t4, t5 = 0.7, 3.0, 5.4, 8.2, 10.6
clip.steps([
    (t1, "a page is 8 or 16 kB: the disk may not write it all at once"),
    (t2, "so a copy of the whole page goes somewhere safe first"),
    (t3, "then the power fails in the middle of the page write"),
    (t4, "recovery puts the safe copy over the torn page"),
    (t5, "redo needs a whole page to start from. Now it has one"),
])
NS = 8


class Stack:
    """A page as horizontal pieces, so that half of it can be new."""

    def __init__(self, x, y, w, h, color, t, title=None):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.box = clip.box(w + 0.18, h + 0.18, PANEL, LINE, 0.03, x=x, y=y, z=Z_ROW, radius=0.08)
        self.box.show(t)
        self.p = []
        dh = h / NS
        for i in range(NS):
            r = clip.rect(w, dh - 0.045, color, x=x, y=y + h / 2 - dh * (i + 0.5), z=Z_TEXT, radius=0.03)
            r.fade(t + 0.03 * i, 0.75, 0.25)
            self.p.append(r)
        if title:
            clip.text(title, x, y + h / 2 + 0.33, 0.22, WHITE, "center", "bold").show(t)

    def paint(self, t, i, color):
        self.p[i].tint(t, color, 0.12)


PY = -1.85
for j, (x0, safe, sub) in enumerate(((L_X0, "WAL", "first change to a page after a checkpoint"),
                                     (R_X0, "doublewrite buffer", "every page, before it is written in place"))):
    d = 0.12 * j
    tray = clip.box(7.1, 1.75, None, LINE, 0.025, x=x0 + 3.57, y=1.55, radius=0.1)
    clip.text(safe, -3.53, 1.15, 0.25, WHITE, weight="bold", parent=tray, z=0.1)
    clip.text(sub, -3.53 + (len(safe) + 1) * clip.ADV * 0.25, 1.15, 0.2, MUTED, parent=tray, z=0.1)
    tray.show(0.3 + d)
    mem = Stack(x0 + 1.4, PY, 1.7, 1.8, GREEN, 0.4 + d, "in memory")
    disk = Stack(x0 + 5.7, PY, 1.7, 1.8, AMBER, 0.5 + d, "on disk")
    l1 = clip.text("new version", x0 + 1.4, PY - 1.25, 0.2, GREEN, "center", "bold")
    l2 = clip.text("old version", x0 + 5.7, PY - 1.25, 0.2, AMBER, "center", "bold")
    l1.show(0.7 + d)
    l2.show(0.8 + d)

    # 2. the safe copy
    sx = x0 + 1.4
    te = fly(clip, t2 + 0.3 + d, (mem.x, mem.y), (sx, 1.55), 1.9, 2.0, GREEN, 0.6, scale=0.68)
    copy = Stack(sx, 1.55, 1.2, 1.2, GREEN, te - 0.05)
    c1 = clip.text("full page image" if j == 0 else "whole copy", sx + 0.95, 1.75, 0.22, GREEN, weight="bold")
    c2 = clip.text("inside the log record" if j == 0 else "written and fsynced", sx + 0.95, 1.38, 0.2, MUTED)
    c1.rise(te + 0.1)
    c2.rise(te + 0.2)

    # 3. the write is cut short
    ar = clip.arrow((x0 + 2.55, PY), (x0 + 4.55, PY), color=RED, width=0.06, head=0.2)
    ar.draw(t3 + 0.1 + d, 0.35)
    l2.hide(t3 + 0.5, 0.2)
    for i in range(NS // 2):
        disk.paint(t3 + 0.45 + 0.16 * i + d, i, GREEN)
        clip.sfx(t3 + 0.45 + 0.16 * i, "tick")
    tc = t3 + 1.2
    crash(clip, tc, x0 + 3.55, PY + 0.75, 0.01, 0.01, label=None, hold=1.5, scale=0.75)
    for r in mem.p:
        r.fade(tc + 0.1, 0.0, 0.25)
    mem.box.kids[1].tint(tc + 0.1, DIM, 0.2)
    l1.hide(tc + 0.1, 0.2)
    ar.fade(tc + 0.2, 0.0, 0.25)
    disk.box.kids[1].tint(tc + 0.2, RED, 0.2)
    torn = clip.pill("torn: half new, half old", x0 + 5.7, PY - 1.27, 0.2, RED, BG)
    torn.pop(tc + 0.5, sfx=None)

    # 4. repair
    if j == 1:
        ck = clip.text("the checksum is wrong", x0 + 4.6, PY, 0.2, RED, "right", "bold")
        ck.rise(t4 + 0.15, 0.1, 0.3)
    else:
        ck = clip.text("not even checked", x0 + 4.6, PY, 0.2, MUTED, "right", "bold")
        ck.rise(t4 + 0.15, 0.1, 0.3)
    tf = fly(clip, t4 + 0.7, (sx, 1.55), (disk.x, disk.y), 1.38, 1.38, GREEN, 0.7, scale=1.4)
    torn.hide(tf - 0.1, 0.15)
    ck.hide(tf - 0.1, 0.2)
    for i in range(NS):
        disk.p[i].tint(tf + 0.03 * i, GREEN, 0.15)
    disk.box.kids[1].tint(tf, GREEN, 0.2)
    ok = clip.pill("whole again", x0 + 5.7, PY - 1.27, 0.2, GREEN, BG)
    ok.pop(tf + 0.15, sfx="confirm")

    # 5. redo
    ar2 = clip.text("then redo runs →", x0 + 4.6, PY, 0.21, WHITE, "right", "bold")
    ar2.rise(t5 + 0.3 + d, 0.1, 0.3, sfx="note")
clip.finish(hold=2.3)
