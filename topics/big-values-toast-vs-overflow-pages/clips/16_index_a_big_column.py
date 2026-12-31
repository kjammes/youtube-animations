"""16 · Indexing a big column: the whole value is refused in both engines. Index the
first 100 characters: an expression in PostgreSQL, a prefix in InnoDB.

Article: "Indexes and big values".
"""
from bigvalue import *

clip = Clip("16_index_a_big_column", "indexing a big column", number=16)
engines(clip, 0.15, y=2.9, bottom=-3.3)
PY, PH = -0.75, 2.9


class Side:
    def __init__(self, x0, limit, lab, t):
        self.x0 = x0
        self.v = Block(clip, x0 + 0.05, PY, 2.7, 1.5, GREEN, "notes, 200 kB", 0.24); self.v.show(t)
        self.px = x0 + 3.9
        self.page = clip.box(3.1, PH, PANEL, LINE, 0.03, x=self.px + 1.55, y=PY, radius=0.08); self.page.show(t + 0.1)
        clip.text("index page", self.px + 0.02, PY + PH / 2 + 0.28, 0.25, WHITE, weight="bold").rise(t + 0.1)
        h = PH * limit
        self.slot = clip.rect(2.9, h, PANEL_HI, x=self.px + 1.55, y=PY + PH / 2 - 0.1 - h / 2, z=Z_PANEL + 0.1, radius=0.05)
        self.slot.fade(t + 0.4, 1.0, 0.3)
        self.so = clip.outline(2.9, h, WHITE, 0.025, x=self.px + 1.55, y=PY + PH / 2 - 0.1 - h / 2, z=Z_PANEL + 0.12, radius=0.05)
        self.so.fade(t + 0.4, 1.0, 0.3)
        self.sy = PY + PH / 2 - 0.1 - h / 2
        self.lab = clip.text(lab, self.px + 1.55, PY + PH / 2 - 0.1 - h - 0.27, 0.21, MUTED, "center"); self.lab.show(t + 0.6)

    def bounce(self, t, msg):
        x = self.v.x
        self.v.move(t, x=self.px - 2.75, dur=0.35, ease="in")
        self.v.tint(t + 0.32, RED, 0.08)
        self.page.kids[1].tint(t + 0.32, RED, 0.08)
        clip.sfx(t + 0.33, "error")
        self.v.move(t + 0.36, x=x, dur=0.5, ease="out")
        self.v.tint(t + 0.9, GREEN, 0.4)
        self.page.kids[1].tint(t + 0.9, LINE, 0.4)
        self.err = clip.note(t + 0.5, msg, self.x0 + 0.02, -2.75, 0.22, RED, weight="bold", sfx=None)

    def prefix(self, t, ref):
        cut = Block(clip, self.v.x, PY, 0.22, 1.5, RED, z=Z_FX)
        cut.show(t, 0.15); clip.sfx(t, "mark")
        cut.move(t + 0.5, x=self.px + 0.25, y=self.sy, dur=0.7)
        cut.resize(t + 0.5, 1.7, 0.34, 0.7)
        clip.sfx(t + 0.5, "whoosh")
        cut.tint(t + 1.3, GREEN, 0.3)
        tx = clip.text("first 100 chars", self.px + 0.25 + 0.85, self.sy, 0.2, WHITE, "center", "bold", z=Z_FX + 0.3); tx.show(t + 1.2)
        ptr = clip.text(ref, self.px + 2.1, self.sy, 0.22, BLUE, weight="bold"); ptr.show(t + 1.4)
        return cut


L = Side(L_X0, 1 / 3, "at most about a third of a page", 0.3)
R = Side(R_X0, 3072 / 16384, "a key of at most 3,072 bytes", 0.4)
clip.sfx(0.3, "appear")
clip.steps([
    (0.4, "an index entry has to be small, in both engines"),
    (2.2, "PostgreSQL: a value too big for an entry makes this fail"),
    (4.6, "MySQL refuses a TEXT column without a length"),
    (8.0, "so index the start of the value: here, 100 characters"),
    (10.5, "an expression in PostgreSQL, a prefix in MySQL"),
])
kw = dict(y=2.1, size=0.23, type_cps=52)
q1 = clip.sql(2.0, "CREATE INDEX ON accounts (notes);", x=L_X0, **kw)
L.bounce(q1.t_done + 0.2, "an index entry is never moved out of line")
q2 = clip.sql(4.3, "CREATE INDEX idx_notes ON accounts (notes);", x=R_X0, prompt="mysql>", **kw)
R.bounce(q2.t_done + 0.15, "ERROR 1170 (42000): … used in key specification without a key length")
q1.fade(7.8, 0.0, 0.25); q2.fade(7.8, 0.0, 0.25)
L.err.fade(7.8, 0.0, 0.25); R.err.fade(7.8, 0.0, 0.25)
q3 = clip.sql(8.0, "CREATE INDEX ON accounts (left(notes, 100));", x=L_X0, **kw)
q4 = clip.sql(8.3, "CREATE INDEX idx_notes ON accounts (notes(100));", x=R_X0, prompt="mysql>", **kw)
L.prefix(9.3, "→ tuple"); R.prefix(9.6, "id 2")
clip.note(10.7, "used when the query has the same expression", L_X0 + 0.02, -2.75, 0.23, GREEN)
clip.note(11.1, "serves notes LIKE 'invincible%'", R_X0 + 0.02, -2.75, 0.23, GREEN)
clip.sfx(10.7, "confirm")
clip.finish(end=13.8)
