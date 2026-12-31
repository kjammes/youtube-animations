"""09 · The 8-byte trailer: a checksum finds a damaged page, and the LSN in
header and trailer finds a page that was only half written.

Article: "The trailer".
"""
from cindex import *

clip = Clip("09_trailer", "the trailer: damaged and torn pages", number=9)
N, PW, SH = 8, 3.3, 0.36
YT = 1.75


class PageStack:
    """A page as a stack: header, N strips of content, trailer."""
    def __init__(self, x, head, trail, t, a=1.0):
        self.x = x
        self.h = cell(clip, head, x, YT, PW, 0.52, 0.21)
        self.strips = []
        for i in range(N):
            y = YT - 0.5 - i * (SH + 0.05)
            r = clip.rect(PW, SH, LINE, x=x, y=y, z=Z_PANEL, radius=0.04)
            r.fade(t + 0.1 + 0.04 * i, a, 0.25)
            self.strips.append(r)
        self.yb = YT - 0.5 - (N - 1) * (SH + 0.05) - 0.5
        self.t = cell(clip, trail, x, self.yb, PW, 0.52, 0.21)
        self.h.fade(t, a); self.t.fade(t + 0.4, a)
        self.labs = []
        for y, s in ((YT, "header"), (self.yb, "trailer")):
            l = clip.text(s, x - PW / 2 - 0.12, y, 0.18, MUTED, "right", "medium").fade(t + 0.4, a)
            self.labs.append(l)


div = clip.line((0, 3.2), (0, -3.3), LINE, 0.02); div.draw(0.2, 0.6)
LX, RX = -4.5, 3.1
for x, a, b, t in ((-7.25, "checksum", "of the page's contents", 0.2), (0.35, "LSN", "of the last change", 5.6)):
    h1 = clip.text(a, x, 2.85, 0.3, WHITE, weight="bold")
    h2 = clip.text(b, x + (len(a) + 1) * clip.ADV * 0.3, 2.85, 0.2, MUTED)
    for h in (h1, h2):
        if t > 1:
            h.fade(0.3, 0.25)
        h.show(t)

# --- left: checksum
A = PageStack(LX, "a41c9e02", "a41c9e02", 0.4)
t = 2.3
clip.steps([
    (0.4, "written to disk with its checksum, in header and trailer"),
    (t, "read back: InnoDB recomputes it and compares"),
    (t + 1.6, "a mismatch: an error, and the page is not used"),
    (5.6, "header and trailer also store the last change's LSN"),
    (7.4, "a crash in the middle of a write: half new, half old"),
    (9.4, "the two LSNs disagree: the page is torn"),
    (11.0, "InnoDB recovers it from the doublewrite buffer"),
])
A.strips[4].tint(t - 0.2, RED, 0.15)
dmg = clip.text("damaged", LX, YT - 0.5 - 4 * (SH + 0.05), 0.19, WHITE, "center", "bold", z=Z_TOP); dmg.show(t - 0.2)
clip.sfx(t - 0.2, "strike")
sx = LX + PW / 2 + 0.25
for i in range(N):
    A.strips[i].fade(t + 0.35 + 0.1 * i, 0.6, 0.08).fade(t + 0.45 + 0.1 * i, 1.0, 0.2)
    clip.sfx(t + 0.35 + 0.1 * i, "tick")
clip.note(t + 1.2, "recomputed", sx, A.yb + 0.85, 0.18, MUTED)
clip.note(t + 1.3, "5b07d3e8", sx, A.yb + 0.5, 0.23, RED, weight="bold", sfx=None)
ne = clip.text("≠", sx, A.yb, 0.4, RED, "left", "heavy"); ne.pop(t + 1.6, sfx=None)
lit(A.t, t + 1.6)
clip.pill("corrupted", sx + 0.4, A.yb, 0.21, RED, BG, align="left").pop(t + 1.75, sfx="error")

# --- right: LSN
B = PageStack(RX, "LSN 7210", "LSN 7210", 0.5, 0.25)          # waits, dimmed, until its turn
for g in [B.h, B.t] + B.labs + B.strips:
    g.show(5.6)
for r in B.strips:
    r.tint(6.6, AMBER, 0.3); r.fade(6.6, 0.3, 0.3)
t = 7.5
B.h.txt.swap(t, "LSN 7384", GREEN); B.h.stroke.tint(t, GREEN, 0.2)
for i in range(4):
    B.strips[i].tint(t + 0.25 + 0.2 * i, GREEN, 0.15); clip.sfx(t + 0.25 + 0.2 * i, "tick")
bx = RX + PW / 2 + 0.2
ym = YT - 0.5 - 3.5 * (SH + 0.05)
cut = clip.bar(PW + 0.3, 0.05, RED, x=RX - PW / 2 - 0.15, y=ym, z=Z_FX); cut.obj.scale.x = 0.001
cut.fade(t + 1.15, 1.0, 0.03); cut.scale_x(t + 1.15, 1.0, 0.2)
crash = clip.pill("crash", bx + 0.05, ym, 0.22, RED, BG, align="left"); crash.pop(t + 1.2, sfx="error")
nw = clip.note(t + 0.5, "new", RX - PW / 2 - 0.12, YT - 0.5 - 1.5 * (SH + 0.05), 0.2, GREEN, "right", sfx=None)
ol = clip.note(t + 1.4, "old", RX - PW / 2 - 0.12, YT - 0.5 - 5.5 * (SH + 0.05), 0.2, AMBER, "right", sfx=None)
t = 9.4
hh = lit(B.h, t + 0.1); lit(B.t, t + 0.3); clip.sfx(t + 0.1, "mark")
q = clip.note(t + 0.4, "≠ 7384", bx, B.yb, 0.26, RED, weight="bold")
t = 11.0
crash.hide(t, 0.2); cut.hide(t, 0.2); q.hide(t, 0.2); nw.hide(t, 0.2); ol.hide(t, 0.2)
dw = cell(clip, "doublewrite buffer", bx + 1.05, ym, 2.05, 0.6, 0.21, stroke=GREEN)
dw.pop(t + 0.1)
clip.sfx(t + 0.4, "whoosh")
for i in range(4, N):
    B.strips[i].tint(t + 0.45 + 0.1 * (i - 4), GREEN, 0.2)
B.t.txt.swap(t + 0.9, "LSN 7384", GREEN, sfx="confirm")
unlit(B.h, t + 0.6, stroke=GREEN); unlit(B.t, t + 0.95, stroke=GREEN)
clip.finish(hold=1.9)
