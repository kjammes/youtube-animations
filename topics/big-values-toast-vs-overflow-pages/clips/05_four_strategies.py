"""05 · The four storage strategies as two gates: may the value be compressed, may
it move out of line? ALTER TABLE moves notes from EXTENDED to EXTERNAL.

Article: "Four strategies".
"""
from bigvalue import *

clip = Clip("05_four_strategies", "four storage strategies", number=5)

LANES = [("PLAIN", "integer", 1.65), ("EXTENDED", "text, varchar, jsonb, bytea", 0.4), ("EXTERNAL", "nothing by default", -0.85),
         ("MAIN", "a few types, such as numeric", -2.1)]
LH = 1.1
G1, G2, OUT = -0.35, 3.15, 5.0
for x, s in ((-7.0, "strategy, default for"), (G1, "compress?"), (G2, "move out?")):
    clip.text(s, x, 2.5, 0.24, MUTED, "left" if x < -6 else "center", "medium").rise(0.2)
tb = clip.box(2.2, 5.0, PANEL, LINE, 0.03, x=6.1, y=-0.22, radius=0.1)
tb.show(0.3)
clip.text("toast table", 6.1, 2.5, 0.24, MUTED, "center", "medium").rise(0.3)
clip.sfx(0.2, "appear")

yes = {"PLAIN": (0, 0), "EXTENDED": (1, 1), "EXTERNAL": (0, 1), "MAIN": (1, 0.5)}
names, lanes, gates = {}, {}, {}
for i, (n, d, y) in enumerate(LANES):
    t = 0.3 + 0.12 * i
    b = clip.box(12.0, LH, PANEL, LINE, 0.025, x=-1.2, y=y, radius=0.08)
    b.show(t); lanes[n] = b
    a = clip.text(n, -7.0, y + 0.2, 0.3, MUTED, weight="bold"); a.show(t + 0.1); names[n] = a
    clip.text(d, -7.0, y - 0.22, 0.21, MUTED).show(t + 0.1)
    for k, gx in enumerate((G1, G2)):
        ok = yes[n][k]
        g = Group(clip, gx, y, Z_FX + 0.3)
        clip.rect(1.45, 0.4, PANEL_HI, z=0.0, parent=g, radius=0.2)
        o = clip.outline(1.45, 0.4, LINE, 0.03, parent=g, z=0.01, radius=0.2)
        tx = clip.text({0: "no", 1: "yes", 0.5: "last resort"}[ok], 0, 0, 0.22, MUTED, "center", "bold", z=0.05, parent=g)
        g.show(t + 0.15)
        gates[n, k] = (o, tx, ok)

clip.steps([
    (0.6, "PLAIN: never compressed and never moved"),
    (2.7, "EXTENDED: compress first, then move out if it is still too big"),
    (5.1, "EXTERNAL: move out as it is, so substr can read just a part"),
    (7.3, "MAIN: compress, and move out only as a last resort"),
    (9.4, "ALTER TABLE changes the strategy of one column"),
])

VX = -3.55
BH = 0.5


def gate(t, n, k):
    o, tx, ok = gates[n, k]
    c = GREEN if ok == 1 else WHITE if ok else RED
    o.tint(t, c, 0.15); tx.tint(t, c, 0.15)
    clip.sfx(t, "confirm" if ok == 1 else "tick")


def on(t, n, prev=None):
    if prev:
        lanes[prev].kids[1].tint(t, LINE, 0.3); names[prev].tint(t, MUTED, 0.3)
    lanes[n].kids[1].tint(t, WHITE, 0.3); names[n].tint(t, WHITE, 0.3)


y = dict((n, y) for n, _, y in LANES)
# PLAIN: a small value, both gates say no, it stays in the tuple
on(0.8, "PLAIN")
v = Block(clip, VX, y["PLAIN"], 0.5, BH, GREEN, "200", 0.22); v.show(1.0)
gate(1.3, "PLAIN", 0); gate(1.65, "PLAIN", 1)
clip.note(1.9, "stays", VX + 0.7, y["PLAIN"], 0.22, GREEN)

# EXTENDED
on(2.8, "EXTENDED", "PLAIN")
v = Block(clip, VX, y["EXTENDED"], 2.4, BH, GREEN); v.show(2.9)
gate(3.2, "EXTENDED", 0)
v.resize(3.3, 0.8, None, 0.5); clip.sfx(3.3, "whoosh")
v.move(3.8, x=1.0, dur=0.4)
gate(4.1, "EXTENDED", 1)
v.move(4.25, x=5.35, dur=0.5)
clip.sfx(4.25, "whoosh")
def pointer(t, n):
    Block(clip, VX, y[n], 0.24, BH, BLUE).show(t)
    clip.note(t + 0.1, "pointer", VX + 0.4, y[n], 0.22, BLUE)
pointer(4.6, "EXTENDED")

# EXTERNAL
on(5.2, "EXTERNAL", "EXTENDED")
v = Block(clip, VX, y["EXTERNAL"], 2.4, BH, GREEN); v.show(5.3)
gate(5.6, "EXTERNAL", 0)
gate(5.95, "EXTERNAL", 1)
v.move(6.1, x=5.2, dur=0.6)
v.resize(6.1, 1.8, None, 0.6)
clip.sfx(6.1, "whoosh")
pointer(6.6, "EXTERNAL")
sb = clip.rect(0.4, BH - 0.1, RED, x=5.55, y=y["EXTERNAL"], z=Z_FX, radius=0.03)
sb.fade(6.8, 0.75, 0.2); clip.sfx(6.8, "mark")

# MAIN
on(7.4, "MAIN", "EXTERNAL")
v = Block(clip, VX, y["MAIN"], 2.4, BH, GREEN); v.show(7.5)
gate(7.8, "MAIN", 0)
v.resize(7.9, 0.8, None, 0.5); clip.sfx(7.9, "whoosh")
gate(8.5, "MAIN", 1)
clip.note(8.8, "stays if it can", VX + 0.95, y["MAIN"], 0.22, GREEN)

# ALTER TABLE
sql = clip.sql(9.5, "ALTER TABLE accounts ALTER COLUMN notes SET STORAGE EXTERNAL;", y=3.25, size=0.25, type_cps=45)
tag = clip.pill("notes", -4.55, y["EXTENDED"] + 0.2, 0.22, WHITE, BG)
tag.pop(9.7)
lanes["MAIN"].kids[1].tint(9.5, LINE, 0.3); names["MAIN"].tint(9.5, MUTED, 0.3)
tag.move(sql.t_done + 0.2, y=y["EXTERNAL"] + 0.2, dur=0.6, ease="inout")
clip.sfx(sql.t_done + 0.2, "whoosh")
lanes["EXTERNAL"].kids[1].tint(sql.t_done + 0.6, RED, 0.3); names["EXTERNAL"].tint(sql.t_done + 0.6, WHITE, 0.3)
clip.finish(hold=1.9)
