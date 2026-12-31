"""13 · The same update with a 5 kB value, in line in both engines: PostgreSQL copies
the compressed 1.7 kB into every new tuple, InnoDB copies none of it.

Article: "Updating" (the second widget case, "the one to look at").
Notes bars: 0.75 units = 1 kB. The update runs three times.
"""
from bigvalue import *

clip = Clip("13_update_balance_in_line", "update the balance, value in line", number=13)
sql = clip.sql(0.4, "UPDATE accounts SET balance = balance + 50 WHERE id = 2;", y=3.2, prompt="sql>", type_cps=45)
engines(clip, 0.15, y=2.45, bottom=-3.3)
K, BH, DY = 0.75, 0.54, 0.8
hp = clip.box(7.0, 3.4, PANEL, LINE, 0.03, x=L_X0 + 3.5, y=-0.1, radius=0.08)
lf = clip.box(7.2, 1.0, PANEL, LINE, 0.03, x=R_X0 + 3.6, y=1.1, radius=0.08)
ud = clip.box(7.2, 1.55, PANEL, LINE, 0.03, x=R_X0 + 3.6, y=-1.025, radius=0.08)
for b, x, y, s, n, t in ((hp, L_X0, 1.9, "heap page 0", "8 kB", 0.25), (lf, R_X0, 1.9, "PRIMARY", "leaf page, 16 kB", 0.35),
                         (ud, R_X0, 0.05, "undo log", "old values", 0.45)):
    b.show(t)
    clip.text(s, x + 0.02, y, 0.25, WHITE, weight="bold").rise(t)
    clip.text(n, x + 0.02 + clip.text_w(s + " ", 0.25) + 0.05, y, 0.21, MUTED).rise(t)
clip.sfx(0.25, "appear")


class Row:
    def __init__(self, x, y, bal, kb, txt, t, z=Z_ROW):
        self.cells = []
        for body, w in (("2", 0.42), ("invincible", 1.35), (str(bal), 0.7)):
            self.cells.append(Block(clip, x, y, w, BH, MUTED, body, 0.23, z=z))
            x += w + 0.04
        self.notes = Block(clip, x, y, kb * K, BH, GREEN, txt, 0.23, z=z)
        self.sx = x + kb * K + 0.2
        for c in self.cells + [self.notes]:
            c.show(t, 0.25)


y0 = 1.1
old = Row(L_X0 + 0.15, y0, 200, 1.667, "1.7 kB", 0.6)
st = clip.text("live", old.sx, y0, 0.23, GREEN, weight="bold"); st.show(0.7)
ino = Row(R_X0 + 0.15, y0, 200, 5.0, "notes, 5 kB", 0.7)
c1 = counter(clip, L_X0 + 0.02, -2.6, "notes copied", "0 B", 0.28, 0.6).show(0.8)
c2 = counter(clip, R_X0 + 0.02, -2.6, "notes copied", "0 B", 0.28, 0.6).show(0.9)

t = sql.t_done + 0.2
clip.steps([
    (0.6, "now 5 kB of text: in line, compressed only in PostgreSQL"),
    (t, "the new tuple copies every column, and all of notes"),
    (t + 2.5, "InnoDB: old balance to undo, new balance in place"),
    (t + 4.7, "run it again, and again: each time the 1.7 kB is copied"),
    (t + 7.4, "a value kept in line costs PostgreSQL on every update"),
])


def pg_update(t, n, bal, total, fast=False):
    """The n-th new tuple (n = 1, 2, 3): the notes slide down from the old one."""
    global old, st
    y = y0 - DY * n
    d = 0.35 if fast else 0.6
    new = Row(L_X0 + 0.15, y, bal, 1.667, "1.7 kB", t + d * 0.6)
    ghost = Block(clip, old.notes.x, old.notes.y, 1.667 * K, BH, RED, z=Z_FX)
    ghost.show(t, 0.1)
    ghost.move(t + 0.1, y=y, dur=d)
    ghost.hide(t + 0.15 + d, 0.3)
    clip.sfx(t + 0.1, "whoosh")
    clip.sfx(t + d, "row")
    new.cells[2].tint(t + d + 0.1, RED, 0.1).tint(t + d + 0.9, MUTED, 0.4)
    for c in old.cells + [old.notes]:
        c.tint(t + d, AMBER, 0.3)
    st.swap(t + d, "old", AMBER, sfx=None)
    st = clip.text("live", new.sx, y, 0.23, GREEN, weight="bold"); st.show(t + d)
    c1.to(t + d + 0.1, total, RED)
    old = new


def inno_update(t, n, was, bal, fast=False):
    u = Block(clip, R_X0 + 0.15, -0.55 - 0.47 * (n - 1), 2.2, 0.4, AMBER, "balance %d" % was, 0.23)
    u.show(t, 0.2); clip.sfx(t, "row")
    d = 0.35 if fast else 0.8
    ino.cells[2].tint(t + d, RED, 0.1).tint(t + d + 0.7, MUTED, 0.3)
    ino.cells[2].relabel(t + d, str(bal))


pg_update(t + 0.4, 1, 250, "1.7 kB")
inno_update(t + 2.7, 1, 200, 250)
c2.to(t + 3.9, "0 B", GREEN)
pg_update(t + 4.9, 2, 300, "3.3 kB", True)
inno_update(t + 5.0, 2, 250, 300, True)
pg_update(t + 6.2, 3, 350, "5 kB", True)
inno_update(t + 6.3, 3, 300, 350, True)
clip.finish(end=t + 9.6)
