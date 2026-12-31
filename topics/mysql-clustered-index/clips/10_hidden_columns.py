"""10 · Every row has two hidden columns. DB_ROLL_PTR leads into the undo log,
where the older versions form a chain from newest to oldest.

Article: "Every row has two hidden columns".
"""
from cindex import *

clip = Clip("10_hidden_columns", "two hidden columns", number=10)
S, PAD = 0.38, 0.26
cols = [("id", 2, "right"), ("DB_TRX_ID", 9, "right"), ("DB_ROLL_PTR", 11, "left"), ("owner", 12, "left"), ("balance", 7, "right")]
W = sum(n * clip.ADV * S + 2 * PAD for _, n, _ in cols)
X0 = -W / 2 - 0.2
P = Table(clip, X0, 2.45, cols, capacity=3, size=S, row_h=0.56, pad=PAD, title="PRIMARY", note="the table", name="PRIMARY")
for r in INNO_ROWS:
    P.add(r[0], [r[0], r[1], r[2], r[3], r[4]])
U = Table(clip, X0, P.y0 - P.H - 1.05, UNDO_COLS, capacity=2, size=0.34, row_h=0.55, pad=0.23, title="undo log", note="old versions, outside the table", name="undo")

# show the declared columns only
clip.sfx(0.2, "appear")
P.panel.show(0.2)
for s in (P.title, P.note, P.sep):
    s.show(0.28)
for i in (0, 3, 4):
    P.header[i].show(0.3)
    for j in (1, 2, 3):
        P.rows[j]["cells"][i].show(0.35 + 0.06 * j)
U.show(3.6)

t = 1.9
clip.steps([
    (0.4, "the table declares three columns"),
    (t, "InnoDB adds two of its own to every row"),
    (4.0, "before a change, the old values go to the undo log"),
    (5.6, "then the row changes, and points at that record"),
    (7.6, "another change, another undo record"),
    (9.6, "the versions form a chain, newest to oldest"),
])
for i in (1, 2):
    c = P.cols[i]
    hl = clip.rect(c["w"] - 0.06, P.H - 0.08, RED, x=P.x0 + c["x"] + c["w"] / 2, y=P.y0 - P.H / 2, z=Z_ROW - 0.15, radius=0.05)
    ti = t + 0.55 * (i - 1)
    clip.sfx(ti, "pop")
    hl.fade(ti, 0.08, 0.25); hl.fade(ti + 1.5, 0.0, 0.5)
    P.header[i].show(ti); P.header[i].tint(ti, RED, 0.01).tint(ti + 1.6, MUTED, 0.4)
    for j in (1, 2, 3):
        P.rows[j]["cells"][i].show(ti + 0.1 + 0.06 * j)
d1 = clip.note(t + 0.15, "who changed the row last", P.x0 + P.cols[1]["x"] + PAD, P.y0 - P.H - 0.32, 0.24, RED, sfx=None)
d2 = clip.note(t + 0.75, "where the version before it is", P.x0 + P.cols[1]["x"] + PAD + 28 * clip.ADV * 0.24, P.y0 - P.H - 0.32, 0.24, RED, sfx=None)
d1.hide(3.5, 0.2); d2.hide(3.5, 0.2)

def undo(t, u):
    U.add(u[0], u, t=t, colors=[BLUE, None, AMBER, None, None])

def change(t, trx, rec, bal):
    P.set(t, 2, "balance", bal, RED, settle=1.6)
    P.set(t + 0.2, 2, "DB_TRX_ID", trx, RED, settle=1.6)
    P.set(t + 0.4, 2, "DB_ROLL_PTR", rec, BLUE)

def ptr(p0, p1, b, t):
    a = clip.arrow(p0, p1, (b, 0), (b, 0), color=BLUE)
    a.draw(t, 0.5)
    return a

undo(4.2, ("U1", "id 2", "balance 200", 750, "-"))
change(5.7, 751, "U1", 250)
xr = max(P.x0 + P.W, U.x0 + U.W) + 0.06
a1 = ptr(P.row_right(2, dx=0.06), U.row_right("U1", dx=0.06), 1.0, 6.4)
undo(7.7, ("U2", "id 2", "balance 250", 751, "U1"))
U.rows["U2"]["cells"][4].tint(7.75, BLUE, 0.01)
change(8.5, 752, "U2", 290)
a1.fade(8.7, 0.0)
ptr(P.row_right(2, dx=0.06), U.row_right("U2", dx=0.06), 1.2, 9.2)
ptr(U.row_left("U2", dx=-0.06), U.row_left("U1", dx=-0.06), -0.7, 9.9)
for k, (T_, key, lab, col) in enumerate(((P, 2, "now: 290", GREEN), (U, "U2", "before: 250", AMBER), (U, "U1", "oldest: 200", AMBER))):
    T_.flash(10.4 + 0.35 * k, key, col, 0.08, hold=None)
    clip.sfx(10.4 + 0.35 * k, "tick")
clip.finish(hold=2.0)
