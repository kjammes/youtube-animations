"""10 · The surprise: scanning 1,000 rows without reading notes. 5 kB values cost
more pages than 200 kB values, because they stay in the row.

Article: "Scanning", the first table (34 / 250 / 11 and 17 / 334 / 5 pages) and the
widget's rows per page (30, 4, 99 and 61, 3, 200). Rows are drawn to scale by area.
"""
from bigvalue import *

clip = Clip("10_the_middle_is_worst", "the middle size is the worst", number=10)
sql = clip.sql(0.3, "SELECT id FROM accounts;", y=3.2, prompt="sql>")
engines(clip, 0.15, y=2.4, bottom=-3.3)
PW, PH, PY = 2.5, 4.0, -0.75
KB = 3.1 / 334                                   # bar length per page read


class Side:
    def __init__(self, x0, label, sets):
        """sets: (caption, rows per page, columns, share of notes, notes colour, fill, pages read)"""
        self.x0, self.sets = x0, sets
        self.card = Card(clip, x0 + PW / 2, PY, PW, PH, label=label, size=0.22)
        self.card.show(0.4)
        self.rows, self.nums, self.bars = [], [], []
        self.per = None
        for i, (cap, n, cols, share, col, fill, pages) in enumerate(sets):
            h = (PH - 0.14) * fill
            a, b = rows_in(clip, x0 + PW / 2, PY + PH / 2 - 0.07 - h / 2, PW - 0.1, h, n, cols, share, col,
                           gap=0.12 if n < 10 else 0.28)
            self.rows.append((a, b))

    def size(self, t, i, color=WHITE):
        cap, n, cols, share, col, fill, pages = self.sets[i]
        if i:
            for s in self.rows[i - 1]:
                s.fade(t, 0.0, 0.2)
        a, b = self.rows[i]
        a.fade(t + 0.15, 0.85, 0.3); b.fade(t + 0.15, 0.7 if col == GREEN else 0.9, 0.3)
        clip.sfx(t + 0.15, "row")
        s = "%d rows per page" % n
        if self.per is None:
            self.per = clip.text(s, self.x0 + PW / 2, PY - PH / 2 - 0.3, 0.26, WHITE, "center", "bold")
            self.per.rise(t + 0.2)
        else:
            self.per = self.per.swap(t + 0.2, s)
        bx, by = self.x0 + PW + 0.45, 0.95 - 1.55 * i
        c = clip.text(cap, bx, by, 0.24, WHITE, weight="medium"); c.rise(t + 0.5)
        bar = clip.bar(pages * KB, 0.46, color, x=bx, y=by - 0.45)
        bar.obj.scale.x = 0.001
        bar.fade(t + 0.7, 1.0, 0.05)
        d = 0.25 + 0.9 * pages / 334
        bar.scale_x(t + 0.7, 1.0, d, "inout")
        for k in range(min(9, 1 + pages // 30)):
            clip.sfx(t + 0.7 + 0.11 * k, "tick")
        num = clip.text(str(pages), bx + pages * KB + 0.15, by - 0.45, 0.42, color, "left", "heavy")
        num.fade(t + 0.7 + d, 1.0, 0.25)
        clip.sfx(t + 0.7 + d, "swap")
        return bar, num


L = Side(L_X0, "one 8 kB heap page", [
    ("200 B, in line", 30, 1, 0.76, GREEN, 0.97, 34),
    ("5 kB, compressed in line", 4, 1, 0.96, GREEN, 0.85, 250),
    ("200 kB, out of line", 99, 3, 0.22, BLUE, 0.99, 11)])
R = Side(R_X0, "one 16 kB leaf page", [
    ("200 B, in line", 61, 2, 0.77, GREEN, 0.99, 17),
    ("5 kB, in line", 3, 1, 0.985, GREEN, 0.95, 334),
    ("200 kB, off page", 200, 5, 0.25, BLUE, 1.0, 5)])
for S in (L, R):
    clip.text("pages read, 1,000 rows", S.x0 + PW + 0.45, 1.45, 0.22, MUTED, weight="medium").rise(0.6)

clip.steps([
    (1.2, "200 B of notes: many rows share a page"),
    (3.9, "5 kB stays in the row, so only 4 or 3 rows fit"),
    (5.9, "the same query now reads far more pages"),
    (7.6, "200 kB moves out, and the pages are dense again"),
    (10.1, "a few kB per row costs this scan more than 200 kB does"),
])
L.size(1.3, 0); R.size(1.6, 0)
b1, n1 = L.size(4.0, 1, RED)
b2, n2 = R.size(4.8, 1, RED)
L.size(7.7, 2, GREEN); R.size(8.2, 2, GREEN)
for S, i in ((L, 0), (R, 0)):
    o = clip.outline(4.35, 1.15, RED, 0.035, x=S.x0 + PW + 0.3 + 2.17, y=-0.83, z=Z_FX, radius=0.08)
    o.fade(10.3, 1.0, 0.3)
clip.sfx(10.3, "mark")
clip.finish(hold=2.4)
