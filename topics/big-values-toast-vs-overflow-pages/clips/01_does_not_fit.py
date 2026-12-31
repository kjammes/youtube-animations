"""01 · A value that does not fit: 200 kB of notes against an 8 kB and a 16 kB
page, all drawn to the same scale (area = bytes).

Article: "A value that does not fit" + "The same table, with a big column".
"""
from bigvalue import *

clip = Clip("01_does_not_fit", "a value that does not fit", number=1)

CW, CH = 1.12, 1.6                      # one 8 kB page; 200 kB is 25 of them
PY = 1.95
pg = Card(clip, -6.44, PY, CW, CH)
inno = Card(clip, 2.0, PY, 2 * CW, CH)
pg.show(0.15); inno.show(0.25)
clip.sfx(0.15, "appear")
for x, name, sub, t in ((-5.65, PG, "8 kB pages", 0.2), (3.35, INNO, "16 kB pages", 0.3)):
    clip.text(name, x, PY + 0.55, 0.32, WHITE, weight="bold").rise(t)
    clip.text(sub, x, PY + 0.1, 0.24, MUTED).rise(t + 0.1)

# rows of the same size in both pages; the last one is id 2
row2 = []
for cx, cols in ((pg.x, 1), (inno.x, 2)):
    for c in range(cols):
        for i in range(8):
            last = i == 7 and c == cols - 1
            x = cx - cols * CW / 2 + CW * (c + 0.5)
            b = clip.rect(CW - 0.2, 0.11, WHITE if last else DIM, x=x, y=PY + CH / 2 - 0.17 - i * 0.18, z=Z_ROW, radius=0.03)
            b.fade(0.5 + 0.05 * i + 0.1 * c, 1.0, 0.15)
            if last:
                row2.append(b)

clip.steps([
    (0.4, "a row lives in one page, and a page holds many rows"),
    (1.9, "then one row gets 200 kB of text in its notes column"),
    (4.4, "that is 25 PostgreSQL pages…"),
    (6.3, "…or 12.5 InnoDB pages. No row can be that long"),
    (8.5, "so the row keeps a small pointer, and the value goes elsewhere"),
])

# the value grows out of the row
BX, BY, BW, BH = -7.0, -1.6, 14.0, 3.2
cap = clip.text("id 2 · invincible · 200 · notes: 200 kB", -7.0, 0.55, 0.28, WHITE, weight="bold")
cap.rise(2)
for b in row2:
    b.tint(2, RED, 0.2)
v = Block(clip, BX, BY, 0.5, 0.2)
v.show(2.2, 0.2)
v.resize(2.4, BW, BH, 1.3, "inout5")
clip.sfx(2.4, "whoosh")
hero = clip.text("200 kB", 0, BY, 0.9, WHITE, "center", "heavy", z=Z_FX + 0.3)
hero.pop(3.5)
hero.fade(4.4, 0.0, 0.2)
scale = clip.text("pages and value to scale", 7.0, 0.55, 0.22, MUTED, "right")
scale.rise(3.7)

# 25 pages of 8 kB
cells = []
for i in range(25):
    if i < 24:
        x, y, w, h = BX + CW * (i // 2 + 0.5), BY + CH / 2 - CH * (i % 2), CW, CH
    else:
        x, y, w, h = BX + BW - CW / 4, BY, CW / 2, 2 * CH      # the last page, the same area turned
    o = clip.outline(w - 0.05, h - 0.05, RED, 0.035, x=x, y=y, z=Z_FX, radius=0.05)
    o.fade(4.5 + 0.045 * i, 1.0, 0.1)
    o.fade(6.1, 0.0, 0.25)
    clip.sfx(4.5 + 0.045 * i, "tick")
n1 = clip.pill("25 × 8 kB", 0, BY, 0.5, RED, BG)
n1.pop(5.5, sfx="error")
n1.fade(6.25, 0.0, 0.2)
# 12.5 pages of 16 kB
for i in range(13):
    if i < 12:
        x, y, w, h = BX + 2 * CW * (i // 2 + 0.5), BY + CH / 2 - CH * (i % 2), 2 * CW, CH
    else:
        x, y, w, h = BX + BW - CW / 4, BY, CW / 2, 2 * CH
    o = clip.outline(w - 0.05, h - 0.05, RED, 0.035, x=x, y=y, z=Z_FX, radius=0.05)
    o.fade(6.4 + 0.07 * i, 1.0, 0.1)
    o.fade(8.5, 0.0, 0.3)
    clip.sfx(6.4 + 0.07 * i, "tick")
n2 = clip.pill("12.5 × 16 kB", 0, BY, 0.5, RED, BG)
n2.pop(7.4, sfx="error")
n2.fade(8.5, 0.0, 0.2)

# out of the row: a pointer from each row to its value
v.resize(8.7, None, 2.2, 0.6)
v.move(8.7, y=BY - 0.5, dur=0.6)
hero.move_by(8.7, dy=-0.5, dur=0.3, ease="inout")
hero.fade(8.9, 1.0, 0.35)
cap.fade(8.6, 0.0, 0.3)
scale.fade(8.6, 0.0, 0.3)
top = BY - 0.5 + 1.1
for b, c in zip(row2, (pg, inno)):
    b.tint(8.9, BLUE, 0.3)
    x = c.x if c is pg else c.x + CW / 2
    a = clip.arrow((x, PY - CH / 2 - 0.03), (x, top + 0.05), color=BLUE, width=0.05, head=0.2)
    a.draw(9.2 if c is pg else 9.4, 0.5)
clip.note(9.7, "a pointer", -6.2, 0.55, 0.26, BLUE)
clip.note(9.8, "a pointer", 2.8, 0.55, 0.26, BLUE)

clip.finish(hold=1.9)
