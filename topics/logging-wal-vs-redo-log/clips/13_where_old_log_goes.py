"""13 · Where old log goes: PostgreSQL recycles segment files, InnoDB overwrites a ring of fixed size.

Article: "Checkpoints", the figure "Where old log goes" and the last two rows of the table.
"""
import math
from animkit import *
from dbviews import engines, L_X0, R_CX
from logview import *

clip = Clip("13_where_old_log_goes", "where old log goes", number=13)
engines(clip, 0.15, sub_left="WAL segment files, 16 MB each", sub_right="a fixed ring of redo space")
t1, t2, t3, t4, t5 = 0.8, 2.9, 5.4, 7.7, 10.1
clip.steps([
    (t1, "log before the checkpoint isn't needed any more"),
    (t2, "PostgreSQL recycles those files as future segments"),
    (t3, "InnoDB's write position chases the checkpoint round a ring"),
    (t4, "if it catches up, writers wait until pages are flushed"),
    (t5, "written pages move the checkpoint, and that frees space"),
])

# left: six files; the first two are recycled and go to the end
FW, FH, FY = 1.06, 2.3, 0.45
sx = [L_X0 + 0.62 + 1.2 * i for i in range(6)]
files = []
for i in range(6):
    g = clip.box(FW, FH, PANEL, LINE, 0.03, x=sx[i], y=FY, radius=0.08)
    f = clip.rect(FW - 0.14, FH - 0.14, GREEN, y=-(FH - 0.14) / 2, parent=g, z=0.05, anchor="bottom", radius=0.05, follow=False)
    g.fill = f
    g.name = clip.text("file %d" % (i + 1), 0, FH / 2 + 0.24, 0.2, MUTED, "center", "medium", parent=g, z=0.1)
    g.rise(0.3 + 0.06 * i)
    files.append(g)
for i, lvl in enumerate((1, 1, 1, 1, 0.35)):
    files[i].fill.obj.scale.y = lvl
    files[i].fill.fade(0.6 + 0.06 * i, 0.16, 0.3)
files[5].fill.obj.scale.y = 0.001


def label(i, body, color, t):
    s = clip.text(body, sx[i], FY - FH / 2 - 0.28, 0.19, color, "center", "bold", z=Z_FX)
    s.rise(t, 0.1, 0.3)
    return s


cm = Mark(clip, sx[0] - 0.6, FY, "checkpoint", BLUE, True, FH + 0.85)
cm.label.obj.location.x = 0.5
cm.show(0.7)
w5 = label(4, "writing", WHITE, 0.9)
n6 = label(5, "next", MUTED, 0.95)
clip.sfx(t1 + 0.5, "whoosh")
cm.move(t1 + 0.5, x=sx[2] - 0.6, dur=0.7, ease="inout")
for i in (0, 1):
    files[i].fill.tint(t1 + 0.9 + 0.1 * i, DIM, 0.3)
    files[i].name.tint(t1 + 0.9, DIM, 0.3)
files[4].fill.scale(t1 + 0.3, 1.0, 3.2, "linear", sy=0.95)

r0, r1 = label(0, "recycled", AMBER, t1 + 1.3), label(1, "recycled", AMBER, t1 + 1.4)
tr = t2 + 0.6
for s in (r0, r1, w5, n6):
    s.hide(tr - 0.05, 0.15)
clip.sfx(tr, "whoosh")
cm.move(tr, x=sx[0] - 0.6, dur=0.8, ease="inout")
for i in (0, 1):
    g = files[i]
    g.fill.fade(tr, 0.0, 0.3)
    g.move(tr, y=FY - 3.0, dur=0.35, ease="inout")
    g.move(tr, x=sx[4 + i], dur=0.85, ease="inout")
    g.move(tr + 0.55, y=FY, dur=0.4, ease="out")
    files[i].name.swap(tr + 0.6, "file %d" % (7 + i), MUTED, sfx=None)
for i in range(2, 6):
    files[i].move(tr, x=sx[i - 2], dur=0.8, ease="inout")
label(2, "writing", WHITE, tr + 0.95)
for i, b in ((0, "redo starts"), (1, "needed"), (3, "next"), (4, "next"), (5, "next")):
    label(i, b, BLUE if i == 0 else MUTED, tr + 0.95 + 0.04 * i)
note1 = clip.note(t4 + 0.5, "if a checkpoint is late, WAL keeps being written:", L_X0 + 0.05, -2.3, 0.21, MUTED)
note2 = clip.note(t4 + 0.6, "free disk space is the hard limit", L_X0 + 0.05, -2.65, 0.21, MUTED, sfx=None)

# right: the ring
CX, CY, RO, RI, N = R_CX, -0.2, 1.95, 1.35, 40


def ang(k):
    return math.radians(90 - 360.0 * k / N)


seg = []
for k in range(N):
    a0, a1 = ang(k + 0.06), ang(k + 0.94)
    pts = [(r * math.cos(a), r * math.sin(a)) for r, a in ((RI, a0), (RO, a0), (RO, a1), (RI, a1))]
    s = clip._mesh(clip._name("segment"), pts, [(0, 1, 2, 3)], GREEN if 5 <= k < 14 else LINE, CX, CY, Z_TEXT, None, 0.0, True)
    s.show(0.4 + 0.01 * k, 0.3)
    seg.append(s)


class Hand:
    def __init__(self, k, body, color, t, r):
        self.k, self.r = k, r
        self.g = Group(clip, CX, CY, Z_ARROW, name=clip._name("hand"))
        clip.rect(0.055, RO - RI + 0.24, color, x=0, y=(RO + RI) / 2, parent=self.g, z=0)
        self.g.obj.rotation_euler[2] = ang(k) - math.pi / 2
        self.p = clip.pill(body, *self.at(k), 0.2, color, BG, z=Z_ARROW + 0.1)
        self.g.show(t)
        self.p.show(t)

    def at(self, k):
        return CX + self.r * 1.18 * math.cos(ang(k)), CY + self.r * math.sin(ang(k))

    def step(self, t, k, dur):
        self.g.rotate(t, 90 - 360.0 * k / N - 90, dur, "linear")
        x, y = self.at(k)
        self.p.move(t, x=x, y=y, dur=dur, ease="linear")
        self.k = k


ck = Hand(5, "checkpoint", BLUE, 0.9, 2.42)
wr = Hand(14, "write", RED, 0.95, 2.42)
mid = clip.text("live redo", CX, CY + 0.2, 0.22, GREEN, "center", "bold")
mid2 = clip.text("free space", CX, CY - 0.2, 0.22, MUTED, "center", "bold")
mid.show(1.0)
mid2.show(1.05)


def go(hand, t, k1, dt, color, ease=None):
    """Move hand step by step to k1, painting each segment it passes."""
    k = hand.k
    while k < k1:
        hand.step(t, k + 1, dt)
        seg[k % N].tint(t + dt * 0.5, color, 0.1)
        k += 1
        t += dt
    return t


tw = go(wr, t3 + 0.1, 41, 0.085, GREEN)            # nearly round
clip.sfx(t3 + 0.1, "whoosh")
tw = go(wr, tw, 43, 0.12, GREEN)
stop = clip.pill("writers wait", CX, CY, 0.25, RED, BG)
mid.hide(tw - 0.2, 0.2)
mid2.hide(tw - 0.2, 0.2)
stop.pop(max(tw, t4 + 0.3), sfx="error")
clip.sfx(t5 + 0.2, "whoosh")
tc = go(ck, t5 + 0.2, 22, 0.05, LINE)
stop.hide(t5 + 0.6, 0.2)
free = clip.pill("free again", CX, CY, 0.25, GREEN, BG)
free.pop(t5 + 0.75, sfx="confirm")
go(wr, t5 + 1.0, 49, 0.12, GREEN)
clip.finish(hold=2.0)
