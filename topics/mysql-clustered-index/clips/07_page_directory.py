"""07 · The page directory: four slots over keys 1 to 10. Binary search the
slots, then walk one group: key 6 is found by way of 4, 5, 6.

Article: "The page directory" (figure: slots, owners, groups).
"""
from cindex import *

clip = Clip("07_page_directory", "the page directory", number=7)
rr = RecRow(clip, -0.75)
rr.show(0.3)
SX = {0: -2.4, 1: -0.8, 2: 0.8, 3: 2.4}
OWNER = {0: "inf", 1: 4, 2: 8, 3: "sup"}
GROUPS = [("inf", "inf", 1), (1, 4, 4), (5, 8, 4), (9, "sup", 3)]
SY = 1.75
slots, sl, arr = {}, {}, {}
t = 2.0
dt = clip.text("page directory", -3.2, SY + 0.98, 0.26, WHITE, weight="bold"); dt.rise(t)
dn = clip.text("2-byte slots, in key order", -3.2 + 15 * clip.ADV * 0.26, SY + 0.98, 0.2, MUTED); dn.rise(t + 0.05)
for k in range(4):
    slots[k] = cell(clip, str(OWNER[k]), SX[k], SY, 1.54, 0.66, 0.28 if k in (1, 2) else 0.22, stroke=BLUE, ink=BLUE)
    sl[k] = clip.text("slot %d" % k, SX[k], SY + 0.54, 0.18, MUTED, "center", "medium")
    slots[k].pop(t + 0.12 * k); sl[k].show(t + 0.12 * k)
    p0 = (SX[k], SY - 0.36)
    arr[k] = clip.arrow(p0, rr.top(OWNER[k], dy=0.06), (0, -0.9), (0, 0.9), color=BLUE, width=0.03, head=0.13)
    arr[k].draw(t + 0.5 + 0.15 * k, 0.4)
    rr.cells[OWNER[k]].stroke.tint(t + 0.8 + 0.15 * k, BLUE, 0.2)
br = []
for k, (a, b, n) in enumerate(GROUPS):
    x0, x1 = rr.span(a, b)
    g = clip.bracket(x0, x1, -1.42, "owns %d" % n, MUTED, up=False, size=0.19)
    g.show(t + 1.5 + 0.12 * k)
    br.append(g)

t = 4.9
clip.steps([
    (0.4, "a linked list can't be binary searched"),
    (2.0, "each slot points to the last record of a group: its owner"),
    (t, "find key 6: binary search the slots"),
    (t + 2.5, "it is in slot 2's group, which starts after key 4"),
    (t + 4.6, "walk the links: 4, 5, 6"),
])
ask = clip.pill("key 6?", -5.4, SY, 0.28, RED, BG); ask.pop(t)
lit(slots[1], t + 0.45); clip.sfx(t + 0.45, "tick")
n1 = clip.note(t + 0.55, "4 < 6: go right", SX[1] - 0.1, SY + 0.54, 0.18, RED, "right", sfx=None)
sl[1].hide(t + 0.4, 0.1); sl[0].hide(t + 0.4, 0.1)
unlit(slots[1], t + 1.25, stroke=BLUE); n1.hide(t + 1.3, 0.2)
lit(slots[2], t + 1.4); clip.sfx(t + 1.4, "tick")
sl[2].hide(t + 1.35, 0.1); sl[3].hide(t + 1.35, 0.1)
n2 = clip.note(t + 1.5, "8 ≥ 6: this is the slot", SX[2] - 0.7, SY + 0.54, 0.18, RED, "left", sfx=None)
sl[0].show(t + 1.6); sl[1].show(t + 1.6)
t2 = t + 2.5
arr[0].fade(t2, 0.25); arr[3].fade(t2, 0.25); arr[2].tint(t2, RED)
for j, k in enumerate((5, 6, 7, 8)):
    lit(rr.cells[k], t2 + 0.1 + 0.07 * j, a=0.06)
br[2].tint(t2 + 0.1, RED)
arr[1].tint(t2 + 1.0, RED); lit(rr.cells[4], t2 + 1.1, WHITE, 0.05); clip.sfx(t2 + 1.1, "tick")
t3 = t + 4.6
for j, (a, b) in enumerate(((4, 5), (5, 6))):
    ti = t3 + 0.2 + 0.6 * j
    rr.next[a].tint(ti, RED, 0.15)
    clip.sfx(ti, "tick")
    if b == 5:
        rr.cells[5].hl.fade(ti + 0.15, 0.2, 0.15)
lit(rr.cells[6], t3 + 1.0, GREEN, 0.5, ink=WHITE)
clip.pill("found", rr.x[6], -2.45, 0.24, GREEN, BG).pop(t3 + 1.1, sfx="confirm")
for j, k in enumerate((7, 8)):
    unlit(rr.cells[k], t3 + 0.6, stroke=MUTED if k == 7 else BLUE)
clip.note(t3 + 1.7, "100 records: about 20 slots, 5 comparisons, at most 7 links", 0, -3.1, 0.21, MUTED, align="center")
clip.finish(hold=2.0)
