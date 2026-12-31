"""04 · Which key InnoDB clusters on: the PRIMARY KEY, else the first UNIQUE
index with only NOT NULL columns, else a hidden 6-byte row ID.

Article: "The table is a B+ tree" ("InnoDB picks its key in this order").
"""
from cindex import *

clip = Clip("04_which_key", "which key InnoDB picks", number=4)
Y = [1.75, -0.35, -2.45]
CX, RX, OX = -4.75, 0.35, 3.35
CW, RW, H = 4.3, 4.3, 1.4

rules = []
for k, (a, b) in enumerate((("the PRIMARY KEY", "if the table declares one"),
                            ("the first UNIQUE index", "whose columns are all NOT NULL"),
                            ("a hidden 6-byte row ID", "that InnoDB generates"))):
    g = cell(clip, "", RX, Y[k], RW, H)
    clip.text(a, 0, 0.18, 0.24, WHITE, "center", "bold", z=0.1, parent=g)
    clip.text(b, 0, -0.22, 0.18, MUTED, "center", "medium", z=0.1, parent=g)
    g.show(0.3 + 0.15 * k)
    rules.append(g)
    if k:
        o = clip.text("otherwise ↓", RX, (Y[k - 1] + Y[k]) / 2, 0.19, MUTED, "center", "medium")
        o.show(0.4 + 0.15 * k)
hd = [clip.text(s, x, 2.85, 0.2, MUTED, al, "medium") for s, x, al in
      (("the table", CX, "center"), ("rule", RX, "center"), ("clustered index", OX + 0.1, "left"))]
for s in hd:
    s.show(0.3)

def card(k, name, lines, t):
    g = clip.box(CW, H, PANEL, LINE, 0.025, x=CX, y=Y[k], z=Z_PANEL, radius=0.08)
    clip.text(name, -CW / 2 + 0.25, 0.36, 0.23, WHITE, "left", "bold", z=0.1, parent=g)
    for j, s in enumerate(lines):
        clip.text(s, -CW / 2 + 0.25, -0.04 - 0.36 * j, 0.19, MUTED, "left", "medium", z=0.1, parent=g)
    g.pop(t)
    return g


def ask(k, name, t):
    """A token with the table's name tries rule 1, 2, 3 until one fits. Returns the time of the yes."""
    tok = clip.pill(name, CX + CW / 2 - 0.7, Y[k] + H / 2, 0.19, WHITE, BG)
    tok.pop(t)
    t += 0.45
    for r in range(k + 1):
        tok.move(t, x=RX - RW / 2 + 0.6, y=Y[r] + H / 2, dur=0.45, ease="inout")
        t += 0.5
        yes = r == k
        rules[r].hl.tint(t, GREEN if yes else RED, 0.01)
        rules[r].hl.fade(t, 0.09, 0.15)
        rules[r].stroke.tint(t, GREEN if yes else RED, 0.15)
        tok.kids[0].tint(t, GREEN if yes else RED, 0.15)
        clip.sfx(t, "confirm" if yes else "tick")
        if yes:
            tok.hide(t + 1.2)
            return t
        v = clip.note(t + 0.05, "no", RX + RW / 2 + 0.2, Y[r] + H / 2 - 0.05, 0.24, RED, weight="bold", sfx=None)
        v.hide(t + 0.7, 0.15)
        rules[r].hl.fade(t + 0.55, 0.0, 0.2)
        rules[r].stroke.tint(t + 0.55, GREEN, 0.2)
        t += 0.6
        tok.kids[0].tint(t, WHITE, 0.15)


def result(t, k, head, sub):
    a = clip.arrow((RX + RW / 2 + 0.08, Y[k]), (OX - 0.06, Y[k]), color=GREEN, width=0.035)
    a.draw(t, 0.3)
    clip.note(t + 0.25, head, OX + 0.1, Y[k] + 0.18, 0.27, GREEN, weight="bold")
    clip.note(t + 0.4, sub, OX + 0.1, Y[k] - 0.22, 0.19, MUTED, sfx=None)


card(0, "accounts", ["id     INT PRIMARY KEY", "owner  VARCHAR(40)"], 1.1)
y0 = ask(0, "accounts", 1.6)
result(y0 + 0.15, 0, "clustered on id", "this index is PRIMARY")
b1 = 4.1
card(1, "users", ["email  VARCHAR(40) NOT NULL", "UNIQUE (email)"], b1)
y1 = ask(1, "users", b1 + 0.4)
result(y1 + 0.15, 1, "clustered on email", "the UNIQUE index")
b2 = 7.2
card(2, "events", ["message  VARCHAR(80)", "no key at all"], b2)
y2 = ask(2, "events", b2 + 0.4)
result(y2 + 0.15, 2, "GEN_CLUST_INDEX", "you can't query by its key")
clip.steps([
    (0.5, "every InnoDB table has a clustered index"),
    (1.8, "with a primary key, that is the clustered index"),
    (b1, "without one: the first UNIQUE index that is all NOT NULL"),
    (b2, "with neither, InnoDB generates a hidden row ID"),
])
clip.finish(hold=1.8)
