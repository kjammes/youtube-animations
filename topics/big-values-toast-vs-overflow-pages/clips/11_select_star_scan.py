"""11 · SELECT * over 1,000 rows with 200 kB values: about 10,000 pages when the
text compresses, 27,000 when it does not, 13,000 in InnoDB.

Article: "Scanning", second half (the model: 10,011 / 27,011 / 13,005).
One square = 100 page reads.
"""
from bigvalue import *

clip = Clip("11_select_star_scan", "SELECT * over 1,000 big rows", number=11)
S = 0.26
TOP = 0.85
clip.text(PG, -7.3, 2.35, 0.32, WHITE, weight="bold").rise(0.15)
clip.text(INNO, 3.95, 2.35, 0.32, WHITE, weight="bold").rise(0.25)
dv = clip.line((3.5, 2.5), (3.5, -3.1), LINE, 0.02); dv.draw(0.2, 0.5)
COLS = [(-7.3, 10, "200 kB of text", 11, 9, "≈ 10,000", "1 index + 9 toast pages a row"),
        (-3.95, 27, "200 kB, already compressed", 11, 26, "≈ 27,000", "1 index + 26 toast pages a row"),
        (3.95, 13, "200 kB, off page", 5, 13, "≈ 13,000", "13 overflow pages a row")]

q1 = clip.sql(0.4, "SELECT id FROM accounts;", y=3.2, prompt="sql>")
T2 = 4.0
clip.steps([
    (0.8, "SELECT id over 1,000 rows: 11 pages, or 5"),
    (T2 - 0.3, "SELECT * has to fetch every one of the 1,000 values"),
    (T2 + 1.8, "each PostgreSQL row: one toast index page and its chunks"),
    (T2 + 4.6, "each InnoDB row: its own chain of 13 pages"),
    (T2 + 6.9, "name the columns you need, and none of this is read"),
])
starts = [T2 + 1.9, T2 + 2.7, T2 + 4.7]
nums = []
for (x, n, cap, few, per, total, note), t0 in zip(COLS, starts):
    clip.text(cap, x, 1.65, 0.25, WHITE, weight="medium").rise(0.5)
    frame = clip.outline(n * S + 0.08, 10 * S + 0.08, LINE, 0.025, x=x + n * S / 2, y=TOP - 5 * S, radius=0.04)
    frame.fade(0.6, 1.0, 0.3)
    # SELECT id: 11 pages are about a tenth of one square
    sl = clip.rect((S - 0.05) * few / 100, S - 0.05, GREEN, x=x + 0.025, y=TOP - S / 2, z=Z_ROW, anchor="left")
    sl.fade(1.6, 1.0, 0.2)
    sl.fade(t0, 0.0, 0.15)
    num = clip.text(str(few), x, -2.3, 0.62, GREEN, "left", "heavy")
    num.pop(1.6, sfx="pop")
    pr = clip.text("pages read", x + 0.75, -2.3, 0.24, MUTED); pr.show(1.8)
    pr.fade(t0 - 0.05, 0.0, 0.2)
    nums.append(num)
    # SELECT *: a column of ten squares = 1,000 page reads
    dur = 0.05 * n
    for c in range(n):
        tt = t0 + 0.05 * c
        v, f = [], []
        for r in range(10):
            a, b = c * S + 0.025, -r * S - 0.025
            j = len(v)
            v += [(a, b - S + 0.05), (a + S - 0.05, b - S + 0.05), (a + S - 0.05, b), (a, b)]
            f.append((j, j + 1, j + 2, j + 3))
        m = clip._mesh(clip._name("squares"), v, f, RED, x, TOP, Z_ROW + 0.05, None, 0.0, True)
        m.fade(tt, 0.85, 0.12)
        if c % 2 == 0:
            clip.sfx(tt, "tick")
    k = 4
    for i in range(1, k):
        num = num.swap(t0 + dur * i / k, "{:,}".format(round(n * i / k) * 1000), RED, dur=min(0.2, dur / k - 0.02), dy=0.25, sfx=None)
    num = num.swap(t0 + dur, total, RED, dur=0.3, dy=0.25)
    nt = clip.note(t0 + 0.1, note, x, -2.9, 0.23, MUTED)
lg = clip.text("one square = 100 page reads", 2.99, 0.0, 0.2, MUTED, "right")
lg.obj.location.y = -3.35 - clip.CAP * 0.1
lg.rise(2.2)
q1.fade(T2 - 0.35, 0.0, 0.2)
q2 = clip.sql(T2 - 0.15, "SELECT * FROM accounts;", y=3.2, prompt="sql>")
clip.finish(end=T2 + 9.4)
