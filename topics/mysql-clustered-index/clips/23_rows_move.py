"""23 · A row can move and no index has to know: a page split sends rows to a
new page, and idx_owner, which only stores primary keys, stays correct.

Article: "Every other index goes through the primary key" ("A row can move
...") and the end of "The trailer".
"""
from cindex import *

clip = Clip("23_rows_move", "a row moves, no index has to know", number=23)
S = Table(clip, -7.0, 1.9, [("owner", 12, "left"), ("id", 2, "right")], capacity=5, size=0.34, row_h=0.54, pad=0.24, title="idx_owner",
          note="owner, primary key", name="idx_owner")
for o, i in (("atom eve", 1), ("cecil", 5), ("invincible", 2), ("omni-man", 3)):
    S.add(o, [o, i])
S.show(0.2)
W, RH, XA, XB, YL = 4.0, 0.5, 0.45, 5.05, -0.75
H = 4 * RH + 0.26
root = clip.box(2.6, 0.66, PANEL, MUTED, 0.03, x=(XA + XB) / 2, y=2.1, radius=0.1); 
clip.text("PRIMARY", XA - W / 2 + 0.02, 2.23, 0.357, WHITE, "left", "bold").show(0.3)
def leaf(x, name, t):
    b = clip.box(W, H, PANEL, LINE, 0.03, x=x, y=YL, radius=0.1); b.show(t)
    l = clip.text(name, x - W / 2 + 0.02, YL + H / 2 + 0.24, 0.22, MUTED, weight="medium"); l.show(t)
    return b, l
def slot(i):
    return YL + RH * (1.5 - i)
A, _ = leaf(XA, "leaf page 4", 0.35)
aA = clip.arrow((root.x - 0.6, 1.75), (XA + 0.6, YL + H / 2 + 0.03), (0, -0.5), (0, 0.5), color=MUTED, width=0.03, head=0.13); root.show(3.9 + 1.0)
chips = {}
for j, i in enumerate((1, 2, 3, 5)):
    chips[i] = row_chip(clip, ROWS6[i - 1], XA, slot(j), W - 0.24)
    chips[i].pop(0.7 + 0.08 * j, sfx="row")

t = 2.0
clip.steps([
    (0.5, "a full leaf page, and an index that points into the table"),
    (t, "insert id 4: page 4 has no room"),
    (t + 1.8, "it splits: rows move to a new page, 3 goes up to the parent"),
    (t + 4.6, "omni-man's row moved, but its entry still says 3"),
    (t + 6.7, "a search for 3 finds the row on its new page"),
    (t + 9.0, "entries hold a primary key, not a location"),
])
c4 = row_chip(clip, ROWS6[3], XB, 1.12, W - 0.24)
c4.back.tint(0.0, RED, 0.0)
c4.pop(t + 0.2)
c4.move(t + 0.7, x=XB - 0.55, y=slot(1.0), dur=0.35, ease="in")
A.kids[1].tint(t + 1.05, RED, 0.1).tint(t + 1.7, LINE, 0.4)
full = clip.pill("full", XA + W / 2 - 0.1, YL + H / 2 + 0.24, 0.22, RED, BG, align="right"); full.pop(t + 1.05, sfx="error"); full.hide(t + 2.0)
c4.move(t + 1.1, x=XB, y=1.12, dur=0.4)
s = t + 1.9
B, _ = leaf(XB, "leaf page 9", s)
aB = clip.arrow((root.x + 0.6, 1.75), (XB - 0.6, YL + H / 2 + 0.03), (0, -0.5), (0, 0.5), color=MUTED, width=0.03, head=0.13)
clip.sfx(s + 0.4, "whoosh")
chips[3].move(s + 0.4, x=XB, y=slot(0), dur=0.6, ease="inout")
chips[5].move(s + 0.5, x=XB, y=slot(2), dur=0.6, ease="inout")
c4.move(s + 0.7, y=slot(1), dur=0.5, ease="inout")
c4.back.tint(s + 1.3, PANEL_HI, 0.4)
k3 = cell(clip, "3", root.x, 2.1, 0.62, 0.46, 0.26); k3.pop(s + 1.2)
aA.draw(s + 1.3, 0.4)
aB.draw(s + 1.4, 0.4)
u = t + 4.6
S.flash(u + 0.1, "omni-man", GREEN, 0.09, hold=None)
chip_flash(chips[3], u + 0.3, WHITE, 0.05, 0.9)
clip.pill("no index entry changed", S.x0 + 0.02, S.y0 - S.H - 0.5, 0.26, GREEN, BG, align="left").pop(u + 0.7, sfx="confirm")
v = t + 6.7
hop = clip.arrow(S.row_right("omni-man", dx=0.05), (root.x - 1.34, 1.93), (0.5, 0), (-2.6, -0.3), color=BLUE)
hop.draw(v + 0.1, 0.55)
lit(k3, v + 0.7); clip.sfx(v + 0.7, "tick")
aB.tint(v + 1.0, RED, 0.2)
chip_flash(chips[3], v + 1.4, GREEN, 0.09, None); clip.sfx(v + 1.4, "tick")
clip.finish(end=t + 11.6)
