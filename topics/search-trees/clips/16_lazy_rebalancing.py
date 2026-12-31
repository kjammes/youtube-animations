"""16 · Real databases rebalance lazily: InnoDB merges below 50 %, PostgreSQL
only removes pages that are completely empty.

Article (B-trees): end of "Deleting and merging".
"""
from animkit import *
from treeview import *

clip = Clip("16_lazy_rebalancing", "real databases are lazier", number=16)
clip.steps([
    (0.4, "rebalancing after every delete would cost extra writes"),
    (2.2, "keys get deleted, and pages empty out"),
    (4.4, "InnoDB merges only below MERGE_THRESHOLD: 50 %"),
    (6.8, "PostgreSQL never merges half-empty pages"),
    (9.0, "only a completely empty page leaves the tree"),
])
N_ROWS, PW, PH, BH = 10, 1.7, 3.3, 0.24

def side(x0, title, sub):
    clip.text(title, x0, 2.75, 0.34, WHITE, weight="bold").rise(0.3)
    clip.text(sub, x0, 2.3, 0.21, MUTED, weight="medium").rise(0.4)
    pages = []
    for i in range(3):
        cx = x0 + PW / 2 + i * (PW + 0.55)
        b = clip.box(PW, PH, PANEL, LINE, 0.03, x=cx, y=0.15, radius=0.08)
        b.show(0.4 + 0.08 * i)
        rows = []
        for j in range(N_ROWS):
            r = clip.rect(PW - 0.24, BH, MUTED, x=cx, y=0.15 + PH / 2 - 0.27 - j * (PH - 0.5) / (N_ROWS - 1) - 0.0, z=Z_ROW, radius=0.04)
            r.fade(0.6 + 0.02 * j + 0.08 * i, 1.0, 0.2)
            rows.append(r)
        pages.append((b, rows, cx))
    return pages

pg = side(-7.1, "PostgreSQL", "VACUUM removes deleted entries later")
my = side(0.75, "MySQL (InnoDB)", "tries to merge below the threshold")
div = clip.line((0.0, 2.95), (0.0, -2.9), LINE, 0.02); div.draw(0.3, 0.6)
half = []
for (b, rows, cx) in my:
    l = clip.bar(PW + 0.2, 0.03, AMBER, x=cx - PW / 2 - 0.1, y=0.15, z=Z_FX); l.show(1.2); half.append(l)
hl = clip.text("50 %", my[2][2] + PW / 2 + 0.18, 0.15, 0.2, AMBER, "left", "bold"); hl.show(1.2)

def wipe(t, page, js):
    for k, j in enumerate(js):
        page[1][j].tint(t + 0.05 * k, AMBER, 0.12)
        page[1][j].fade(t + 0.35 + 0.05 * k, 0.0, 0.2)
    clip.sfx(t + 0.3, "vanish")
# both lose the same entries: the middle page drops to 4 of 10, the right one to 5
for P in (pg, my):
    wipe(2.4, P[1], [1, 2, 4, 5, 7, 9])
    wipe(2.9, P[2], [0, 3, 4, 6, 8])
labs = {}
for key, P in (("pg", pg), ("my", my)):
    for i, n in ((0, 10), (1, 4), (2, 5)):
        l = clip.text("%d0 %%" % n, P[i][2], -1.85, 0.26, WHITE if n != 4 else AMBER, "center", "bold")
        l.rise(3.6 + 0.05 * i); labs[key, i] = l

# InnoDB: the middle page moves into the right one
t = 4.6
my[1][0].kids[1].tint(t, AMBER, 0.2)
left = [0, 3, 6, 8]
free = [0, 3, 4, 6]
clip.sfx(t + 0.5, "whoosh")
for k, (j, f) in enumerate(zip(left, free)):
    r = my[1][1][j]
    r.tint(t + 0.2, RED, 0.2)
    r.move(t + 0.5 + 0.06 * k, x=my[2][2], y=my[2][1][f].obj.location.y, dur=0.6, ease="inout")
    r.tint(t + 1.4, MUTED, 0.4)
my[1][0].fade(t + 1.2, 0.25, 0.3); half[1].fade(t + 1.2, 0.0, 0.3)
labs["my", 1].fade(t + 1.1, 0.0, 0.2)
labs["my", 2].swap(t + 1.2, "90 %", GREEN)
clip.note(t + 1.4, "merged: the page is free again", my[0][2] - PW / 2, -2.5, 0.23, GREEN)

# PostgreSQL: 40 % stays; empty goes
t = 6.9
for i in (1, 2):
    pg[i][0].kids[1].tint(t + 0.1 * i, WHITE, 0.2)
clip.sfx(t, "tick")
n1 = clip.note(t + 0.3, "40 % and 50 % full: both stay", pg[0][2] - PW / 2, -2.5, 0.23, WHITE)
t = 9.1
wipe(t, pg[1], [0, 3, 6, 8])
labs["pg", 1].swap(t + 0.6, "0 %", RED)
pg[1][0].kids[1].tint(t + 0.6, RED, 0.2)
n1.fade(t + 0.7, 0.0, 0.2)
pg[1][0].fade(t + 1.2, 0.2, 0.4)
clip.note(t + 1.0, "completely empty: taken out", pg[0][2] - PW / 2, -2.5, 0.23, GREEN)
clip.finish(hold=2.4)
