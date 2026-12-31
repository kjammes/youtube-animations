"""20 · Three lookups: by primary key (one descent), by a secondary index (two
descents), and a covering index that skips the second.

Article: "Search".
"""
from cindex import *

clip = Clip("20_search", "one descent or two", number=20)
iv = inno(clip, undo=False, capacity=3, sec_capacity=3, y=0.85, primary_note="the table")
P, S = iv.primary, iv.sec
iv.show(0.2)
RY = 2.15
roots = {}
for T_, x in ((S, S.x0 + S.W - 0.95), (P, P.x0 + 4.6)):
    g = cell(clip, "root", x, RY, 1.5, 0.5, 0.22, ink=MUTED)
    g.show(0.35)
    roots[T_] = g
def down(T_, t):
    g = roots[T_]
    lit(g, t); clip.sfx(t, "tick")
    a = clip.arrow((g.obj.location.x, RY - 0.28), (g.obj.location.x, T_.y0 + 0.03), (0, -0.2), (0, 0.2), color=RED)
    a.draw(t + 0.15, 0.3)
    return a
def clear(t, arrows, marks):
    for a in arrows:
        a.fade(t, 0.0, 0.2)
    for T_ in (P, S):
        unlit(roots[T_], t, 0.2)
    for T_, k in marks:
        T_.unmark(t, k, 0.2)
XL, XP, XN = -6.9, -2.3, -0.45
def score(t, y, what, n, note, col):
    clip.text(what, XL, y, 0.28, WHITE, weight="medium").rise(t)
    clip.pill(n, XP, y, 0.26, col, BG, align="left").pop(t + 0.15, sfx="confirm" if col == GREEN else "error")
    clip.text(note, XN, y, 0.25, MUTED, weight="medium").rise(t + 0.25)

# 1 by id
q1 = sql(clip, 0.6, "SELECT * FROM accounts WHERE id = 2;", type_cps=58)
t1 = q1.t_done + 0.1
a = down(P, t1)
P.mark(t1 + 0.55, 2, GREEN, 0.09)
score(t1 + 0.9, -1.75, "WHERE id = 2", "1 descent", "the row is in the leaf", GREEN)
e1 = t1 + 2.0
q1.fade(e1, 0.0, 0.25); clear(e1, [a], [(P, 2)])

# 2 by owner
q2 = sql(clip, e1 + 0.2, "SELECT * FROM accounts WHERE owner = 'invincible';", type_cps=58)
t2 = q2.t_done + 0.1
k = ("invincible", 2)
b = down(S, t2)
S.mark(t2 + 0.55, k, RED, 0.09)
idc = S.rows[k]["cells"][1]
idc.tint(t2 + 0.8, BLUE, 0.2)
p0 = S.row_right(k, dx=0.04)
g = roots[P]
hop = clip.arrow(p0, (g.obj.location.x - 0.8, RY), (0.65, 0.0), (-5.9, 0.0), color=BLUE)
hop.draw(t2 + 0.95, 0.5)
c = down(P, t2 + 1.5)
P.mark(t2 + 2.05, 2, GREEN, 0.09)
score(t2 + 2.35, -2.35, "WHERE owner = 'invincible'", "2 descents", "the entry only holds the primary key", AMBER)
e2 = t2 + 3.7
q2.fade(e2, 0.0, 0.25); clear(e2, [b, hop, c], [(S, k), (P, 2)])
idc.tint(e2, WHITE, 0.2)

# 3 covering
q3 = sql(clip, e2 + 0.2, "SELECT id FROM accounts WHERE owner = 'invincible';", type_cps=58)
t3 = q3.t_done + 0.1
down(S, t3)
S.mark(t3 + 0.55, k, GREEN, 0.09)
score(t3 + 0.9, -2.95, "SELECT id … WHERE owner = 'invincible'", "1 descent", "covering index: id is in the entry", GREEN)
clip.steps([
    (0.5, "by primary key: the search ends at the row"),
    (e1, "by owner: the entry gives a primary key, so search again"),
    (e2, "only need the id? it is already in the entry"),
])
clip.finish(hold=1.9)
