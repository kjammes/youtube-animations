"""05 · What a log record holds: which page (physical), and what to do inside it (logical).

Article: "What a log record holds" and its figure. PostgreSQL: "Heap / INSERT, block 0 of accounts: put this tuple
at offset 4". InnoDB: records in a mini-transaction, "PRIMARY leaf page of accounts: update the record at this
position in place".
"""
from animkit import *
from dbviews import engines, L_X0, R_X0, L_CX, R_CX
from logview import *

clip = Clip("05_log_record", "what a log record holds", number=5)
engines(clip, 0.15, sub_left="one WAL record", sub_right="redo records in a mini-transaction")

W, H, GAP = 7.0, 0.52, 0.07
TOP = 2.75


def seg(x, i, name, body, t, dim=False):
    g = clip.box(W, H, PANEL_HI, LINE, 0.025, x=x + W / 2, y=TOP - H / 2 - i * (H + GAP), radius=0.07)
    clip.text(name, -W / 2 + 0.2, 0, 0.21, DIM if dim else WHITE, weight="bold", parent=g, z=0.1)
    clip.text(body, -W / 2 + 2.5, 0, 0.2, DIM if dim else MUTED, parent=g, z=0.1)
    g.rise(t, 0.15)
    return g


L = [seg(L_X0, 0, "Header", "length, xid, record type, checksum …", 0.5),
     seg(L_X0, 1, "Block reference", "which relation file, block 0", 0.6),
     seg(L_X0, 2, "Full page image", "only the first time after a checkpoint", 0.7, True),
     seg(L_X0, 3, "Data", "put this tuple at offset 4", 0.8)]
R = [seg(R_X0, 0, "Type", "update in place", 0.6),
     seg(R_X0, 1, "Tablespace + page number", "PRIMARY leaf page of accounts", 0.7),
     seg(R_X0, 2, "Payload", "where in the page, and the bytes to write", 0.8)]

S = dict(size=0.24, row_h=0.4, width=6.98)
hp = Page(clip, L_X0 + 0.02, -0.85, HEAP_COLS, HEAP_ROWS, title="heap page 0", capacity=4, **S)
pp = Page(clip, R_X0 + 0.02, -0.85, PRIM_COLS, PRIM_ROWS, title="PRIMARY leaf page", capacity=4, **S)
hp.show(0.9)
pp.show(1.0)

t1, t2, t3, t4, t5 = 0.9, 2.9, 5.0, 7.4, 9.9
clip.steps([
    (t1, "a record is not SQL: it names a page and one change to it"),
    (t2, "which page: the physical part"),
    (t3, "what to do inside that page: the logical part"),
    (t4, "physical to a page, logical within it: physiological logging"),
    (t5, "PostgreSQL: one record. InnoDB: a group, all or nothing"),
])


def hl(g, t, color):
    g.kids[1].tint(t, color, 0.25)
    g.kids[2].tint(t, color, 0.25)
    g.kids[3].tint(t, WHITE, 0.25)


tags = []
for k, (g, pg) in enumerate(((L[1], hp), (R[1], pp))):
    hl(g, t2 + 0.2 + 0.15 * k, BLUE)
    p = clip.pill("physical", g.x + W / 2 - 0.15, g.y, 0.18, BLUE, BG, align="right")
    p.pop(t2 + 0.5 + 0.15 * k)
    pg.edge.tint(t2 + 0.8 + 0.15 * k, BLUE, 0.3)
for k, g in enumerate((L[3], R[2])):
    hl(g, t3 + 0.2 + 0.15 * k, RED)
    p = clip.pill("logical", g.x + W / 2 - 0.15, g.y, 0.18, RED, BG, align="right")
    p.pop(t3 + 0.5 + 0.15 * k)
hp.add(4, [4, 751, 0, 4, "rex splode", 400], t=t3 + 1.0)
pp.set(t3 + 1.2, 2, "trx_id", 751, RED, settle=1.6)
pp.set(t3 + 1.25, 2, "balance", 250, RED, settle=1.6)
pp.flash(t3 + 1.2, 2)

for g in (L[1], L[3], R[1], R[2]):
    g.scale(t4 + 0.2, 1.02, 0.25).scale(t4 + 0.7, 1.0, 0.3)

# 5. one record; or a group of them
one = clip.outline(W + 0.16, 4 * H + 3 * GAP + 0.16, GREEN, 0.035, x=L_CX - 0.1, y=TOP - (4 * H + 3 * GAP) / 2, z=Z_FX, radius=0.1)
one.show(t5 + 0.2)
clip.note(t5 + 0.4, "one record: Heap / INSERT", L_X0 + 0.02, TOP - 4 * (H + GAP) - 0.18, 0.21, GREEN)
b2 = seg(R_X0, 3, "2nd record", "another page change", t5 + 0.6)
mt = clip.outline(W + 0.16, 4 * H + 3 * GAP + 0.16, GREEN, 0.035, x=R_CX - 0.1, y=TOP - (4 * H + 3 * GAP) / 2, z=Z_FX, radius=0.1)
mt.show(t5 + 1.1)
clip.note(t5 + 1.3, "one mini-transaction: all or nothing", R_X0 + 0.02, TOP - 4 * (H + GAP) - 0.18, 0.21, GREEN)
clip.sfx(t5 + 1.1, "confirm")

clip.finish(hold=2.3)
