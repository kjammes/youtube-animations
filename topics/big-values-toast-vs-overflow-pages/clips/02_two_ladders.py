"""02 · Two ladders: one value grows, and climbs the rungs of each engine
(PostgreSQL: in line, compressed, out of line; InnoDB: in line, off page).

Article: "The same table, with a big column", the ladder figure.
"""
from bigvalue import *

clip = Clip("02_two_ladders", "what counts as big", number=2)

PX0, PX1, IX0, IX1 = -7.4, -1.45, 1.45, 7.4
W = PX1 - PX0
clip.text(PG, PX0 + 0.02, 3.0, 0.32, WHITE, weight="bold").rise(0.15)
clip.text("8 kB pages", PX0 + 2.0, 3.0, 0.22, MUTED).rise(0.2)
clip.text(INNO, IX0 + 0.02, 3.0, 0.32, WHITE, weight="bold").rise(0.25)
clip.text("16 kB pages", IX0 + 2.45, 3.0, 0.22, MUTED).rise(0.3)


class Zone:
    def __init__(self, x0, y0, y1, title, sub, t):
        self.x0, self.y0, self.y1 = x0, y0, y1
        self.b = clip.box(W, y1 - y0, PANEL, LINE, 0.03, x=x0 + W / 2, y=(y0 + y1) / 2, radius=0.1)
        self.b.show(t)
        self.t = clip.text(title, x0 + 0.25, y1 - 0.34, 0.28, MUTED, weight="bold")
        self.s = clip.text(sub, x0 + 0.25, y1 - 0.72, 0.23, DIM)
        self.t.show(t + 0.1); self.s.show(t + 0.1)
        self.gy = y1 - 1.2

    def on(self, t):
        self.b.kids[1].tint(t, RED, 0.25)
        self.b.kids[0].tint(t, PANEL_HI, 0.25)
        self.t.tint(t, WHITE, 0.25); self.s.tint(t, MUTED, 0.25)
        clip.sfx(t, "mark")

    def off(self, t):
        self.b.kids[1].tint(t, LINE, 0.25)
        self.b.kids[0].tint(t, PANEL, 0.25)
        self.t.tint(t, MUTED, 0.25); self.s.tint(t, DIM, 0.25)


Y0 = -3.2
p1 = Zone(PX0, Y0, -1.55, "in line, as it is", "the row stays under about 2 kB", 0.3)
p2 = Zone(PX0, -1.45, 0.5, "compressed, in line", "compression brings the row back under about 2 kB", 0.42)
p3 = Zone(PX0, 0.6, 2.55, "out of line", "cut into chunks in the toast table", 0.54)
i1 = Zone(IX0, Y0, 0.9, "in line, as it is", "the row fits in half a page, about 8 kB", 0.4)
i2 = Zone(IX0, 1.0, 2.55, "off page", "moved to a chain of overflow pages", 0.55)


def rowglyph(z, t, notes, y=None):
    """The row: grey columns, then the notes part of the given width."""
    y = z.gy if y is None else y
    r = Block(clip, z.x0 + 0.27, y, 1.0, 0.36, MUTED, "id 2", 0.2)
    r.show(t)
    return r, r.x + 1.04


# the gauge
g = Block(clip, -0.55, Y0, 1.1, 0.02)
tag = clip.text("200 B", 0, Y0 + 1.15, 0.36, WHITE, "center", "heavy")
lbl = clip.text("notes", 0, 3.0, 0.24, MUTED, "center", "medium")
lbl.rise(0.4)
lvl = Group(clip, 0, Y0, Z_FX)
clip.rect(2.7, 0.035, RED, parent=lvl)
clip.tri(0.2, RED, x=1.42, parent=lvl)
clip.tri(0.2, RED, x=-1.42, parent=lvl, deg=180)


def grow(t, top, dur=0.7):
    g.resize(t, None, top - Y0, dur)
    g.move(t, y=(top + Y0) / 2, dur=dur)
    lvl.move(t, y=top, dur=dur, ease="inout")
    clip.sfx(t, "whoosh")


clip.steps([
    (0.7, "a small value stays in the row, in both engines"),
    (2.9, "5 kB is over PostgreSQL's line of about 2 kB: compress it"),
    (5.2, "InnoDB's line is half a page, so 5 kB stays as it is"),
    (7.1, "200 kB: PostgreSQL cuts it into chunks in the toast table"),
    (9.2, "InnoDB moves it to overflow pages, not compressed"),
    (11.2, "same plan, different rungs (heights are not to scale)"),
])

g.show(0.7, 0.2); lvl.fade(0.7, 1.0, 0.2)
grow(0.8, -2.35)
tag.show(1.2)
p1.on(1.4); i1.on(1.6)
r, x = rowglyph(p1, 1.45, 0.4)
a1 = Block(clip, x, p1.gy, 0.45, 0.36); a1.show(1.6)
r, x = rowglyph(i1, 1.65, 0.4, y=Y0 + 0.6)
b1 = Block(clip, x, Y0 + 0.6, 0.45, 0.36); b1.show(1.8)

# 5 kB
grow(3.0, -0.45)
tag2 = tag.swap(3.1, "5 kB", dur=0.4)
tag2.move(3.52, y=tag2.y+ 1.9, dur=0.25)
p1.off(3.2); p2.on(3.5)
r, x = rowglyph(p2, 3.5, 2.7)
a2 = Block(clip, x, p2.gy, 2.7, 0.36); a2.show(3.6)
a2.resize(4.1, 0.9, None, 0.6)
clip.sfx(4.1, "whoosh")
clip.note(4.5, "5 kB of text → 1.7 kB", p2.x0 + 2.45, p2.gy, 0.22, GREEN)
r, x = rowglyph(i1, 5.4, 2.7, y=i1.gy - 0.1)
b2 = Block(clip, x, i1.gy - 0.1, 2.7, 0.36, label="5 kB, as it is", size=0.2); b2.show(5.5)
i1.on(5.4)

# 200 kB
grow(7.2, 1.75)
tag2.swap(7.3, "200 kB", dur=0.4)
p2.off(7.3); p3.on(7.6)
r, x = rowglyph(p3, 7.6, 0)
ptr = Block(clip, x, p3.gy, 0.24, 0.36, BLUE); ptr.show(7.7)
ar = clip.arrow((x + 0.3, p3.gy), (x + 1.0, p3.gy), color=BLUE, width=0.04, head=0.15); ar.draw(7.9, 0.3)
for k in range(5):
    c = Block(clip, x + 1.1 + 0.55 * k, p3.gy, 0.48, 0.36); c.show(8.1 + 0.09 * k, 0.2)
    clip.sfx(8.1 + 0.09 * k, "tick")
i1.off(9.2); i2.on(9.4)
gy = i2.gy + 0.02
r, x = rowglyph(i2, 9.4, 0, y=gy)
ptr = Block(clip, x, gy, 0.24, 0.36, BLUE); ptr.show(9.5)
for k in range(3):
    xx = x + 1.05 + 1.05 * k
    ar = clip.arrow((x + 0.3 if k == 0 else xx - 0.38, gy), (xx - 0.04, gy), color=BLUE, width=0.04, head=0.13)
    ar.draw(9.65 + 0.2 * k, 0.25, sfx="draw" if k == 0 else None)
    c = Block(clip, xx, gy, 0.64, 0.46); c.show(9.8 + 0.2 * k, 0.2)
    clip.sfx(9.8 + 0.2 * k, "tick")
clip.finish(end=13.6)
