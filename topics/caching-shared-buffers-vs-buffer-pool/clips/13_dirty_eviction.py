"""13 · Evicting a dirty page costs a write: log record first, then the page, and only then is the frame free.

Article: "Dirty pages" (table rows "a dirty page reaches the front of the queue anyway" and "rule that both obey").
"""
from cacheview import *

clip = Clip("13_dirty_eviction", "evicting a dirty page costs a write", number=13)
FX, WX, LOGX, DX = -2.1, -4.6, 1.4, 5.2
TW, TH = 1.45, 0.75

def lane(y, title, victim, dirty, t):
    tag(clip, t, title, -7.3, y + 1.3, WHITE, 0.26, weight="bold")
    f = clip.box(TW + 0.3, TH + 0.3, PANEL, LINE, x=FX, y=y, z=Z_PANEL)
    f.show(t + 0.1)
    v = Page(clip, victim, FX, y, TW, TH, 0.36, dirty=dirty)
    v.show(t + 0.15)
    d = clip.box(2.9, TH + 0.3, PANEL, LINE, x=DX, y=y, z=Z_PANEL)
    d.show(t + 0.2)
    clip.sfx(t + 0.1, "appear")
    l1 = tag(clip, t + 0.25, "frame", FX, y + 0.78, MUTED, 0.2, "center")
    l2 = tag(clip, t + 0.25, "table file", DX - 1.42, y + 0.78, MUTED, 0.2)
    dt = Page(clip, victim, DX, y, 1.2, 0.6, 0.28, quiet=True)
    dt.show(t + 0.3)
    n = Page(clip, 8, WX, y, TW, TH, 0.36, z=Z_FX)
    l3 = tag(clip, t + 0.6, "waiting", WX, y + 0.78, MUTED, 0.2, "center")
    n.pop(t + 0.5)
    n.flash(t + 0.9, RED, None)
    return f, v, dt, n, l3

def bar(t0, t1, y, body, k=1.15):
    tag(clip, t0, body, FX - TW / 2 - 0.35, y, MUTED, 0.2, "right")
    L = (t1 - t0) * k
    b = clip.bar(L, 0.12, RED, x=FX - TW / 2 - 0.15, y=y, z=Z_FX)
    b.obj.scale.x = 0.001
    b.fade(t0, 1.0, 0.05)
    b.scale_x(t0, 1.0, t1 - t0, "linear")
    return L

# --- clean ----------------------------------------------------------------
Y1 = 1.35
f1, v1, d1, n1, q1 = lane(Y1, "the page to evict is clean", 6, False, 0.2)
t = 2.0
same = tag(clip, t + 0.3, "the same page", DX, Y1 - 0.75, GREEN, 0.2, "center", sfx="note")
d1.flash(t + 0.2, GREEN, None)
v1.evict(t + 1.0, dy=-0.9)
n1.go(t + 1.5, FX, Y1, 0.5)
q1.fade(t + 1.5, 0.0, 0.3)
clip.sfx(t + 1.9, "row")
n1.settle(t + 2.1)
L = bar(t + 1.0, t + 2.0, Y1 - 0.8, "the query waits")
w0 = clip.pill("0 writes", FX - TW / 2 - 0.15 + L + 0.2, Y1 - 0.8, 0.21, GREEN, BG, align="left")
w0.pop(t + 2.1, sfx="confirm")

# --- dirty ----------------------------------------------------------------
Y2 = -1.75
t = 4.7
f2, v2, d2, n2, q2 = lane(Y2, "the page to evict is dirty", 9, True, t)
d2.flash(t + 0.8, AMBER, None)
old = tag(clip, t + 0.9, "an older copy", DX, Y2 - 0.75, AMBER, 0.2, "center", sfx="note")
log = clip.box(2.0, TH + 0.3, PANEL, LINE, x=LOGX, y=Y2, z=Z_PANEL)
lt = clip.text("log", 0, 0.0, 0.26, WHITE, "center", "bold", parent=log, z=0.1)
log.show(t + 0.3)

t = 6.9
T0 = t
rec = clip.pill("change to page 9", FX, Y2, 0.19, AMBER, BG)
rec.pop(t + 0.1, sfx=None)
rec.move(t + 0.45, x=LOGX, dur=0.6, ease="inout")
clip.sfx(t + 0.5, "whoosh")
rec.fade(t + 1.0, 0.0, 0.15)
log.kids[1].tint(t + 1.05, GREEN, 0.15)
lt.swap(t + 1.05, "log ✓", GREEN)
clip.sfx(t + 1.05, "confirm")

t = 8.7
c = Page(clip, 9, FX, Y2, TW, TH, 0.36, z=Z_FX)
c.fade(t, 1.0, 0.05)
c.flash(t, RED, None)
clip.sfx(t + 0.2, "whoosh")
c.hop(t + 0.15, DX, Y2, lift=1.0, dur=1.25)
c.scale(t + 0.6, 0.82, 0.7)
c.fade(t + 1.4, 0.0, 0.2)
old.fade(t + 1.2, 0.0, 0.2)
tag(clip, t + 1.5, "the same page", DX, Y2 - 0.75, GREEN, 0.2, "center")
d2.flash(t + 1.35, GREEN, None)
v2.clean(t + 1.4)

t = 10.8
v2.evict(t + 0.1, dy=-0.0001, dx=0.0, dur=0.35)
n2.go(t + 0.45, FX, Y2, 0.5)
q2.fade(t + 0.45, 0.0, 0.3)
clip.sfx(t + 0.85, "row")
n2.settle(t + 1.1)
L = bar(T0, t + 0.95, Y2 - 0.8, "the query waits", 0.62)
w1 = clip.pill("1 write", FX - TW / 2 - 0.15 + L + 0.2, Y2 - 0.8, 0.21, RED, BG, align="left")
w1.pop(t + 1.1, sfx="error")

clip.steps([
    (0.3, "page 8 needs a frame, and page 6 has to go"),
    (2.0, "the file has the same page 6, so the frame can be reused"),
    (4.7, "a dirty page is newer than its copy in the file"),
    (6.9, "its log record has to reach the log first"),
    (8.7, "then the page is written to the file"),
    (10.8, "only now is the frame free. The query waited for a write"),
])
clip.finish(hold=2.0)
