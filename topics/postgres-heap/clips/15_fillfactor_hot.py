"""15 · Leave room for HOT updates: with a full page the new version goes to
another page (every index gets an entry); with fillfactor 90 it fits.

Article: tip "Leave room for HOT updates" + the paragraph after it.
"""
import math, random
from animkit import *
from heapview import *

clip = Clip("15_fillfactor_hot", "fillfactor and HOT updates", number=15)

sql = clip.sql(0.5, "UPDATE accounts SET balance = 250 WHERE id = 2;", size=0.25)
BAR, GAPB = 0.36, 0.06
PH_IN = 7 * (BAR + GAPB)
PW = 2.1

def panel(cx, title, sub, full):
    g = clip.box(7.3, 5.75, PANEL, LINE, 0.025, x=cx, y=-0.45, radius=0.12)
    clip.text(title, -3.4, 2.5, 0.26, WHITE, "left", "bold", z=0.1, parent=g)
    clip.text(sub, -3.4, 2.1, 0.19, MUTED, "left", "regular", z=0.1, parent=g)
    g.show(0.2)
    p0x, p1x, py = cx - 2.0, cx + 0.3, -0.75
    out = {"g": g, "p0x": p0x, "p1x": p1x, "py": py}
    for k, x in (("p0", p0x), ("p1", p1x)):
        b = clip.box(PW, PH_IN + 0.24, PANEL_HI, MUTED if k == "p0" else LINE, 0.03, x=x, y=py, z=Z_PANEL + 0.1, radius=0.08)
        l = clip.text("page %s" % k[1], x, py + PH_IN / 2 + 0.42, 0.19, MUTED, "center", "medium")
        b.show(0.35); l.show(0.4)
        out[k] = b
    n = 7 if full else 6
    bars = []
    for i in range(n):
        y = py - PH_IN / 2 + BAR / 2 + i * (BAR + GAPB) + 0.02
        r = clip.rect(PW - 0.3, BAR, LINE, x=p0x, y=y, z=Z_TEXT, radius=0.05)
        r.fade(0.6 + 0.06 * i, 1.0, 0.2)
        bars.append(r)
    for i in range(2):
        y = py - PH_IN / 2 + BAR / 2 + i * (BAR + GAPB) + 0.02
        r = clip.rect(PW - 0.3, BAR, LINE, x=p1x, y=y, z=Z_TEXT, radius=0.05)
        r.fade(0.6 + 0.06 * i, 1.0, 0.2)
    if not full:
        ly = py - PH_IN / 2 + 6 * (BAR + GAPB) + 0.01
        for k in range(7):
            d = clip.rect(0.16, 0.025, AMBER, x=p0x - PW / 2 + 0.2 + k * 0.27, y=ly, z=Z_FX)
            d.show(1.0)
        lab = clip.text("90 %", p0x - PW / 2 - 0.1, ly, 0.17, AMBER, "right", "bold")
        lab.show(1.0)
    ix = cx + 2.5
    out["idx"] = []
    for j, name in enumerate(["accounts_pkey", "owner_idx"]):
        b = clip.box(1.8, 0.5, PANEL_HI, LINE, 0.025, x=ix, y=0.55 - j * 1.2, z=Z_PANEL + 0.1, radius=0.08)
        clip.text(name, 0, 0, 0.17, WHITE, "center", "medium", z=0.1, parent=b)
        b.show(0.5)
        out["idx"].append(b)
    out["bars"] = bars
    return out

L = panel(-3.85, "fillfactor = 100", "the default: inserts fill pages up", True)
R = panel(3.85, "fillfactor = 90", "inserts stop at 90 %", False)
for P in (L, R):
    P["bars"][2].tint(0.9, WHITE, 0.3)
    P["old"] = P["bars"][2]

t = sql.t_done + 0.3
clip.steps([
    (t, "the page is full, so the new version can't stay"),
    (t + 1.4, "it goes to another page…"),
    (t + 2.6, "…so every index gets a new entry: not HOT"),
    (t + 4.4, "with fillfactor 90 there is room on the same page"),
    (t + 5.6, "the new version stays: HOT, no index writes"),
    (t + 7.6, "ALTER TABLE accounts SET (fillfactor = 90): new pages only"),
])

# left: bounce, then page 1
P = L
nb = clip.rect(PW - 0.3, BAR, RED, x=P["p0x"], y=P["py"] + PH_IN / 2 + 0.75, z=Z_FX + 0.2, radius=0.05)
nb.fade(t, 1.0, 0.2)
nb.move(t + 0.1, y=P["py"] + PH_IN / 2 + 0.25, dur=0.3, ease="in")
nb.move(t + 0.4, y=P["py"] + PH_IN / 2 + 0.7, dur=0.35, ease="out")
P["p0"].kids[1].tint(t + 0.35, RED, 0.1).tint(t + 0.8, MUTED, 0.4)
ny = P["py"] - PH_IN / 2 + BAR / 2 + 2 * (BAR + GAPB) + 0.02
nb.move(t + 1.4, x=P["p1x"], y=ny, dur=0.7, ease="inout")
clip.sfx(t + 1.4, "whoosh")
lk = clip.arrow((P["p0x"] + PW / 2 - 0.12, P["old"].obj.location.y), (P["p1x"] - PW / 2 + 0.12, ny), (0.5, 0), (-0.5, 0), color=RED, width=0.03, head=0.12)
lk.draw(t + 2.1, 0.4)
for j, b in enumerate(P["idx"]):
    b.kids[1].tint(t + 2.6 + 0.15 * j, RED, 0.2)
    pl = clip.pill("+1 entry", b.x, b.y - 0.5, 0.15, RED, BG)
    pl.pop(t + 2.7 + 0.15 * j)
nh = clip.pill("not HOT", P["p0x"] - PW / 2, -3.0, 0.2, RED, BG, align="left")
nh.pop(t + 3.0, sfx="error")

# right: fits in the reserved space
P = R
t2 = t + 4.4
nb2 = clip.rect(PW - 0.3, BAR, RED, x=P["p0x"], y=P["py"] + PH_IN / 2 + 0.75, z=Z_FX + 0.2, radius=0.05)
nb2.fade(t2, 1.0, 0.2)
ny2 = P["py"] - PH_IN / 2 + BAR / 2 + 6 * (BAR + GAPB) + 0.02
nb2.move(t2 + 0.15, y=ny2, dur=0.6, ease="out5")
lk2 = clip.arrow((P["p0x"] + PW / 2 - 0.12, P["old"].obj.location.y), (P["p0x"] + PW / 2 - 0.12, ny2), (0.55, 0), (0.55, 0), color=GREEN, width=0.03, head=0.12)
lk2.draw(t2 + 0.9, 0.45)
for j, b in enumerate(P["idx"]):
    pl = clip.pill("no change", b.x, b.y - 0.5, 0.15, GREEN, BG)
    pl.pop(t2 + 1.4 + 0.15 * j)
hh = clip.pill("HOT", P["p0x"] - PW / 2, -3.0, 0.2, GREEN, BG, align="left")
hh.pop(t2 + 1.6, sfx="confirm")

clip.finish(hold=2.4)
