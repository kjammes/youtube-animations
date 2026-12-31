"""21 · ORDER BY id DESC LIMIT 14 over 40 rows: start at the right end, walk
back across one page boundary, stop at 27. Id 12 is never reached.

Article: "Descending order with LIMIT".
"""
from cindex import *

clip = Clip("21_desc_limit", "descending order with LIMIT", number=21)
CW, CH, G = 0.55, 0.6, 0.05
PW, PH, PG = 5 * CW + 4 * G + 0.34, 2 * CH + G + 0.34, 0.42
YP = 0.55
cells, px = {}, {}
for p in range(4):
    x = (p - 1.5) * (PW + PG)
    px[p] = x
    b = clip.box(PW, PH, PANEL, LINE, 0.03, x=x, y=YP, radius=0.09); b.show(0.2 + 0.08 * p)
    l = clip.text("page %d" % (p + 1), x - PW / 2 + 0.02, YP + PH / 2 + 0.24, 0.22, MUTED, weight="medium"); l.show(0.25 + 0.08 * p)
    for k in range(10):
        i = p * 10 + k + 1
        c = cell(clip, str(i), x - PW / 2 + 0.17 + CW / 2 + (k % 5) * (CW + G), YP + (CH + G) / 2 - (k // 5) * (CH + G), CW, CH, 0.24, stroke=LINE)
        c.show(0.35 + 0.08 * p + 0.015 * k)
        cells[i] = c
lk = {}
for p in range(3):
    a, b = px[p] + PW / 2 + 0.03, px[p + 1] - PW / 2 - 0.03
    r = clip.arrow((a, YP + 0.14), (b, YP + 0.14), color=MUTED, width=0.03, head=0.12); r.draw(0.7, 0.25, sfx=None)
    lk[p] = clip.arrow((b, YP - 0.14), (a, YP - 0.14), color=MUTED, width=0.03, head=0.12); lk[p].draw(0.75, 0.25, sfx=None)
q = sql(clip, 0.8, "SELECT id FROM accounts WHERE id >= 12 ORDER BY id DESC LIMIT 14;", type_cps=44)
t = q.t_done + 0.2
clip.text("rows returned", -7.0, -1.45, 0.23, MUTED, weight="medium").rise(t)
OY = -2.05
n = clip.text("0 / 14", 7.1, -1.45, 0.3, WHITE, "right", "heavy"); n.rise(t)

T0, DT = t + 1.6, 0.21
order = list(range(40, 26, -1))
def when(j):
    return T0 + DT * j + (1.2 if j >= 10 else 0)
clip.steps([
    (t, "the range ends at the last row, so the scan starts there"),
    (T0, "walk back through page 4: ten rows"),
    (T0 + DT * 10, "follow the link to the previous page"),
    (when(10), "four more rows, and LIMIT 14 stops the scan"),
    (when(13) + 0.9, "id 12, where the range begins, is never reached"),
])
cells[12].stroke.tint(t + 0.3, WHITE, 0.2)
bx = px[1] - PW / 2 + 0.17 + CW / 2 + (CW + G)
lo = clip.pill("the range: id >= 12", bx, YP - PH / 2 - 0.38, 0.22, WHITE, BG, align="center"); lo.pop(t + 0.3)
st = clip.pill("start", px[3] + PW / 2, YP + PH / 2 + 0.26, 0.22, RED, BG, align="right"); st.pop(t + 0.9)
size = 0.36
x = -7.0
for j, i in enumerate(order):
    ti = when(j)
    lit(cells[i], ti, RED, 0.3, 0.08); clip.sfx(ti, "tick")
    cells[i].hl.tint(ti + 0.25, GREEN, 0.2); cells[i].hl.fade(ti + 0.25, 0.25, 0.2); cells[i].stroke.tint(ti + 0.25, GREEN, 0.2)
    s = str(i) + ("," if i != 27 else "")
    clip.text(s, x, OY, size, GREEN, "left", "bold").rise(ti + 0.05, 0.1, 0.2)
    x += 14.1 / 14
    n = n.swap(ti, "%d / 14" % (j + 1), GREEN if j == 13 else WHITE, dur=0.18, sfx=None)
st.hide(T0 + 0.6)
lk[2].tint(T0 + DT * 10 + 0.2, RED, 0.2); clip.sfx(T0 + DT * 10 + 0.2, "whoosh", 0.7)
stop = clip.pill("stop", cells[27].obj.location.x, YP - PH / 2 - 0.38, 0.22, RED, BG); stop.pop(when(13) + 0.35, sfx="confirm")
e = when(13) + 0.9
for i in (*range(1, 12), *range(13, 27)):
    cells[i].txt.tint(e + 0.1, DIM, 0.3)
clip.finish(hold=2.0)
