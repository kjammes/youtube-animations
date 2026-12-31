"""08 · Row formats: DYNAMIC keeps only the pointer of a long value in the record,
COMPACT and REDUNDANT keep its first 768 bytes too, so fewer rows share a leaf.

Article: "Row formats".
Scale: rows drawn to scale (by area) in a 16 kB page (60 B of small columns, 20 B pointer, 768 B prefix).
"""
from bigvalue import *

clip = Clip("08_row_formats", "row formats: what stays in the record", number=8)
PW, PH = 2.5, 4.4
PCY = -0.85
panels = {}
for x0, name, sub, t in ((-7.2, "DYNAMIC", "the default in MySQL 8", 0.15), (0.3, "COMPACT, REDUNDANT", "older formats", 0.25)):
    clip.text(name, x0, 2.75, 0.34, WHITE, weight="bold").rise(t)
    clip.text(sub, x0, 2.32, 0.24, MUTED).rise(t + 0.05)
    c = Card(clip, x0 + PW / 2, PCY, PW, PH, label="a leaf page")
    c.show(t + 0.1)
    panels[name[0]] = (x0, c)
clip.sfx(0.15, "appear")
dv = clip.line((-0.1, 2.9), (-0.1, -3.2), LINE, 0.02); dv.draw(0.2, 0.5)

clip.steps([
    (0.4, "one long value in each record. How much of it stays?"),
    (2.4, "DYNAMIC: only a 20-byte pointer, all of it goes off page"),
    (4.7, "COMPACT and REDUNDANT: the first 768 bytes stay as well"),
    (7.0, "that makes every row bigger, so a leaf holds fewer of them"),
    (9.8, "small rows keep the leaf pages dense"),
])

RY = 0.6
rec = {}
for k in "DC":
    x0, c = panels[k]
    x = x0 + PW + 0.5
    clip.text("one record", x, 1.35, 0.22, MUTED).rise(0.6)
    h = Block(clip, x, RY, 0.6, 0.5, MUTED, "id 2", 0.2); h.show(0.7)
    v = Block(clip, x + 0.64, RY, 3.0, 0.5, GREEN, "a long value", 0.22); v.show(0.8)
    rec[k] = (x, v)
OY = -1.0
for k, t, keep in (("D", 2.5, 0), ("C", 4.8, 0.95)):
    x, v = rec[k]
    vx = x + 0.64
    if keep:
        pre = Block(clip, vx, RY, keep, 0.5, GREEN, "768 B", 0.2); pre.show(t, 0.1)
    v.move(t + 0.15, x=vx, y=OY, dur=0.6)
    v.relabel(t + 0.4, "the rest" if keep else "the whole value")
    clip.sfx(t + 0.15, "whoosh")
    px = vx + (keep + 0.04 if keep else 0)
    p = Block(clip, px, RY, 0.3, 0.5, BLUE); p.show(t + 0.35, 0.2)
    a = clip.arrow((px + 0.15, RY - 0.28), (px + 0.15, OY + 0.29), color=BLUE, width=0.045, head=0.16)
    a.draw(t + 0.75, 0.35)
    clip.note(t + 0.9, "20-byte pointer", px + 0.42, RY - 0.0, 0.22, BLUE)
    clip.note(t + 1.0, "overflow pages", vx, OY - 0.5, 0.22, MUTED)

# fill the leaf pages, rows to scale
PAD = 0.07
usable = PH - 2 * PAD
for k, bytes_, split, t in (("D", 80, 0.25, 7.2), ("C", 848, 788 / 848, 7.2)):
    x0, c = panels[k]
    n = 16000 // bytes_
    rh = usable / n
    groups = 25 if k == "D" else n
    per = n // groups
    for g in range(groups):
        yy = c.y + PH / 2 - PAD - usable * (g + 0.5) / groups
        a, b = rows_in(clip, c.x, yy, PW - 0.1, usable / groups, per, 4 if k == "D" else 1, notes=split,
                       notes_color=BLUE if k == "D" else GREEN, gap=0.3 if k == "D" else 0.14)
        tt = t + 0.07 * g
        a.fade(tt, 0.9, 0.1); b.fade(tt, 0.9 if k == "D" else 0.62, 0.1)
        clip.sfx(tt, "tick")
x, _ = rec["D"]
clip.note(9.0, "many rows", x, -2.35, 0.34, GREEN, weight="bold")
x, _ = rec["C"]
clip.note(9.2, "far fewer rows", x, -2.35, 0.34, RED, weight="bold")
clip.finish(end=13.0)
