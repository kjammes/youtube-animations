"""09 · Reading one row: SELECT id ignores the pointer, SELECT * follows it.
Page reads for 200 kB of text: 2 and 1 against 12 and 14.

Article: "Reading: detoasting only when asked", "Reading" (InnoDB), "Reading one row".
"""
from bigvalue import *

clip = Clip("09_select_id_vs_star", "SELECT id or SELECT *", number=9)
engines(clip, 0.15, y=2.4, bottom=-3.3)
Y1, Y2, H1, H2 = 1.05, -0.95, 1.15, 1.2
pk = Card(clip, -6.85, Y1, 1.05, H1, label="index", size=0.2, inside="id 2")
hp = Card(clip, -3.1, Y1, 5.6, H1, label="heap page 0", size=0.2)
ti = Card(clip, -6.85, Y2, 1.05, H2, label="toast index", size=0.2, inside="41007")
tp = [Card(clip, -5.6 + i * 0.6, Y2, 0.5, H2, slots=4, used=4 if i < 8 else 2, last=0.4 if i == 8 else 1.0) for i in range(9)]
tl = clip.text("toast table, 9 pages", -3.2, Y2 + 0.8, 0.2, MUTED, "center", "medium")
lf = Card(clip, 3.75, Y1, 7.1, H1, label="PRIMARY, a leaf page", size=0.2)
ov = Chain(clip, 0.2, Y2, 13, 0.44, H2, 0.115, last=0.5, size=0.18)
ol = clip.text("overflow pages, 13 in a chain", 3.75, Y2 + 0.8, 0.2, MUTED, "center", "medium")
for i, c in enumerate([pk, hp, ti] + tp):
    c.show(0.3 + 0.03 * i)
lf.show(0.4); ov.show(0.5, 0.02); tl.show(0.5); ol.show(0.6)
clip.sfx(0.3, "appear")


def row(x, y, w):
    out = []
    for body, wd in (("2", 0.45), ("invincible", 1.5), ("200", 0.8)):
        b = Block(clip, x, y, wd, 0.5, MUTED, body, 0.24); b.show(0.6)
        out.append(b); x += wd + 0.04
    p = Block(clip, x, y, w, 0.5, BLUE, "pointer", 0.24); p.show(0.65)
    return out, p


r1, p1 = row(-5.35, Y1, 1.3)
r2, p2 = row(1.45, Y1, 1.3)
c1 = counter(clip, L_X0 + 0.02, -2.6, "page reads", "0", 0.3, 0.7).show(0.7)
c2 = counter(clip, R_X0 + 0.02, -2.6, "page reads", "0", 0.3, 0.7).show(0.8)

q1 = clip.sql(0.7, "SELECT id FROM accounts WHERE id = 2;", y=3.2, prompt="sql>")
t = q1.t_done + 0.2                                                        # about 2.3
q2t = t + 3.0
clip.steps([
    (t, "SELECT id reads the row and ignores the pointer"),
    (q2t, "SELECT * needs the value, so the pointer is followed"),
    (q2t + 2.0, "PostgreSQL: the toast index, then 9 pages of chunks"),
    (q2t + 4.2, "InnoDB: the chain, one page after another"),
    (q2t + 6.6, "a query that doesn't name notes never pays for it"),
])
G = 0.14                                                                   # beat between page reads


def beat(c, n, t, color=WHITE):
    c.to(t, n, color, dur=min(0.1, G - 0.03), sfx=None)


pk.read(t + 0.2); beat(c1, 1, t + 0.2)
hp.read(t + 0.6); beat(c1, 2, t + 0.6, GREEN)
r1[0].tint(t + 0.7, GREEN)
lf.read(t + 1.1); beat(c2, 1, t + 1.1, GREEN)
r2[0].tint(t + 1.2, GREEN)
n1 = clip.pill("toast table never opened", -2.2, -2.6, 0.24, GREEN, BG); n1.pop(t + 1.5, sfx="confirm")
n2 = clip.pill("overflow pages never opened", 5.3, -2.6, 0.24, GREEN, BG); n2.pop(t + 1.65, sfx=None)

# SELECT *
q1.fade(q2t - 0.25, 0.0, 0.2)
q2 = clip.sql(q2t - 0.05, "SELECT * FROM accounts WHERE id = 2;", y=3.2, prompt="sql>", type_cps=45)
for n in (n1, n2):
    n.fade(q2t - 0.2, 0.0, 0.2)
for c in (pk, hp, lf):
    c.reset(q2t - 0.2)
r1[0].tint(q2t - 0.2, MUTED); r2[0].tint(q2t - 0.2, MUTED)
beat(c1, 0, q2t - 0.2, MUTED); beat(c2, 0, q2t - 0.2, MUTED)
u = q2t + 1.2
pk.read(u); beat(c1, 1, u)
hp.read(u + 0.35); beat(c1, 2, u + 0.35)
for b in r1:
    b.tint(u + 0.4, GREEN)
u = q2t + 2.15
p1.tint(u, WHITE, 0.15).tint(u + 0.4, BLUE, 0.3)
ti.read(u + 0.1); beat(c1, 3, u + 0.1)
for i, c in enumerate(tp):
    c.read(u + 0.45 + G * i, 0.2); beat(c1, 4 + i, u + 0.45 + G * i, RED if i == 8 else WHITE)
u = q2t + 4.3
lf.read(u); beat(c2, 1, u)
for b in r2:
    b.tint(u + 0.05, GREEN)
p2.tint(u + 0.1, WHITE, 0.15).tint(u + 0.5, BLUE, 0.3)
for i, c in enumerate(ov.cards):
    c.read(u + 0.35 + G * i, 0.2); beat(c2, 2 + i, u + 0.35 + G * i, RED if i == 12 else WHITE)
clip.finish(end=q2t + 6.6 + 2.2)
