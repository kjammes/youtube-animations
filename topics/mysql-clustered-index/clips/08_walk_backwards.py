"""08 · The record before key 7: records only point forward, so start at the
owner of the previous slot (key 4) and walk 5, 6 until the next one is 7.

Article: "Walking backwards inside a page".
"""
from cindex import *

clip = Clip("08_walk_backwards", "walking backwards inside a page", number=8)
YR = -0.35
rr = RecRow(clip, YR)
rr.show(0.3)
SL = {}
for k, (a, b, own) in enumerate((("inf", "inf", "inf"), (1, 4, 4), (5, 8, 8), (9, "sup", "sup"))):
    x0, x1 = rr.span(a, b)
    lab = "slot %d" % k if k in (0,) else ("slot %d, owner %s" % (k, own))
    SL[k] = clip.bracket(x0, x1, YR - 0.68, lab, MUTED, up=False, size=0.19)
    SL[k].show(1.0 + 0.1 * k)
    if own != "inf":
        rr.cells[own].stroke.tint(1.2, BLUE, 0.2)
chip = sql(clip, 0.8, "SELECT * FROM accounts ORDER BY id DESC;")
t = chip.t_done + 0.3
clip.steps([
    (t, "the scan is on key 7 and needs the record before it"),
    (t + 1.9, "records only point forward: there is no link back"),
    (t + 3.9, "jump to the owner of the slot before: key 4"),
    (t + 5.7, "walk forward: 4, 5, 6"),
    (t + 7.3, "the next record is 7, so the answer is 6"),
])
for j, k in enumerate((10, 9, 8, 7)):
    lit(rr.cells[k], t + 0.15 * j, WHITE if k != 7 else RED, 0.05 if k != 7 else 0.12); clip.sfx(t + 0.15 * j, "tick")
    if k != 7:
        unlit(rr.cells[k], t + 0.15 * j + 0.3, stroke=BLUE if k == 8 else MUTED)
here = clip.pill("the scan is here", rr.x[7], 1.05, 0.2, RED, BG); here.pop(t + 0.7)
t1 = t + 1.9
back = clip.arrow((rr.x[7] - 0.2, YR + 0.42), (rr.x[6] + 0.2, YR + 0.42), (0, 0.55), (0, 0.55), color=RED)
back.draw(t1 + 0.1, 0.4)
here.move(t1, x=rr.x[8] + 0.55, dur=0.3)
no = clip.pill("no such link", rr.x[6] - 0.3, 1.05, 0.2, AMBER, BG, align="right"); no.pop(t1 + 0.6, sfx="error")
back.fade(t1 + 1.1, 0.0); no.hide(t1 + 1.6)
t2 = t + 3.9
SL[2].tint(t2, RED)
jump = clip.arrow((rr.x[7] - 0.25, YR + 0.42), (rr.x[4] + 0.1, YR + 0.42), (0, 1.7), (0, 1.7), color=BLUE)
jump.draw(t2 + 0.3, 0.55)
SL[2].tint(t2 + 0.7, MUTED); SL[1].tint(t2 + 0.7, BLUE)
lit(rr.cells[4], t2 + 0.8, BLUE, 0.15)
jl = clip.note(t2 + 0.8, "through the page directory", (rr.x[7] + rr.x[4]) / 2, 1.45, 0.2, BLUE, align="center")
t3 = t + 5.7
jump.fade(t3, 0.0); jl.hide(t3)
for j, (a, b) in enumerate(((4, 5), (5, 6))):
    ti = t3 + 0.2 + 0.5 * j
    rr.next[a].tint(ti, RED, 0.15); clip.sfx(ti, "tick")
    lit(rr.cells[b], ti + 0.15, RED, 0.12)
t4 = t + 7.3
rr.next[6].tint(t4, RED, 0.15); clip.sfx(t4, "tick")
unlit(rr.cells[5], t4 + 0.2)
rr.cells[6].hl.tint(t4 + 0.5, GREEN, 0.01); rr.cells[6].hl.fade(t4 + 0.5, 0.5, 0.2); rr.cells[6].stroke.tint(t4 + 0.5, GREEN, 0.2)
clip.pill("the record before 7", rr.x[6], 1.05, 0.22, GREEN, BG, align="right").pop(t4 + 0.6, sfx="confirm")
clip.note(t4 + 1.1, "each step back walks at most one group: about eight links", 0, -2.35, 0.22, MUTED, align="center")
clip.finish(hold=2.0)
