"""06 · One update in both: one Heap record against two mini-transactions. Nothing is on disk yet.

Article: "Insert and update" (the balance update of id 2) and the SQL of "What a log record holds".
Records and LSNs from the widget: 1680; 1048 and 1128.
"""
from animkit import *
from dbviews import engines, L_X0, R_X0
from logview import *

clip = Clip("06_one_update", "one update, two logs", number=6)
engines(clip, 0.15, y=2.5, bottom=-3.45)
K = dict(h=0.52, size=0.2, title_dy=0.72)
wal = LogStrip(clip, L_X0, 1.25, 7.15, title="WAL buffers", **K)
red = LogStrip(clip, R_X0, 1.25, 7.15, title="log buffer", **K)
S = dict(size=0.22, row_h=0.36, width=7.1)
hp = Page(clip, L_X0 + 0.02, 0.0, HEAP_COLS, HEAP_ROWS, lsn=1000, title="heap page 0", capacity=4, **S)
pp = Page(clip, R_X0 + 0.02, 0.0, PRIM_COLS, PRIM_ROWS, lsn=1000, title="PRIMARY leaf page", capacity=3, **S)
up = Page(clip, R_X0 + 0.02, -2.2, UNDO_COLS, [], lsn=1000, title="undo page", capacity=2, size=0.2, row_h=0.32, width=7.1)
for i, o in enumerate((wal, red, hp, pp, up)):
    o.show(0.3 + 0.08 * i)

sql = clip.sql(0.7, "UPDATE accounts SET balance = balance + 50 WHERE id = 2;", prompt="sql>", size=0.25)
t1 = sql.t_done + 0.2
t2, t3, t4, t5 = t1 + 2.1, t1 + 3.9, t1 + 6.0, t1 + 8.1
clip.steps([
    (t1, "PostgreSQL adds a new tuple and sets xmax on the old one"),
    (t2, "one record covers both, and the page takes its LSN"),
    (t3, "InnoDB, mini-transaction 1: the undo record"),
    (t4, "mini-transaction 2: the row is changed in place"),
    (t5, "both logged the change before any page is written to disk"),
])

hp.set(t1 + 0.2, 2, "xmax", 751, RED, settle=2.4)
hp.add(4, [4, 751, 0, 2, "invincible", 250], t=t1 + 0.5)
hp.tint_row(t1 + 1.1, 2, MUTED, 0.4, cols=["lp", "xmin", "id", "owner", "balance"])
wal.add(1680, "Heap / HOT_UPDATE", w=3.0, t=t2 + 0.1, sub="+ full page image")
hp.set_lsn(t2 + 0.6, 1680)
hp.dirty(t2 + 0.8)

up.add("h", ["header", 751, "active", "", ""], t=t3 + 0.2)
up.add("U1", ["U1", 751, "update", "id 2", "balance 200, trx 750"], t=t3 + 0.35)
red.add(1048, "mtr: undo page", w=1.9, t=t3 + 0.8)
up.set_lsn(t3 + 1.1, 1048)
up.dirty(t3 + 1.3)

pp.set(t4 + 0.2, 2, "trx_id", 751, RED, settle=2.0)
pp.set(t4 + 0.25, 2, "balance", 250, RED, settle=2.0)
pp.flash(t4 + 0.2, 2)
red.add(1128, "mtr: PRIMARY page", w=2.2, t=t4 + 0.8)
pp.set_lsn(t4 + 1.1, 1128)
pp.dirty(t4 + 1.3)

n1 = clip.pill("1 record", L_X0 + 7.1, 2.5, 0.22, WHITE, BG, align="right")
n1.pop(t5 + 0.2)
n2 = clip.pill("2 mini-transactions", R_X0 + 7.1, 2.5, 0.22, WHITE, BG, align="right")
n2.pop(t5 + 0.35)
d = clip.box(7.1, 0.9, PANEL, LINE, 0.025, x=L_X0 + 3.57, y=-2.75, radius=0.1)
clip.text("on disk, in both", -3.3, 0.18, 0.21, WHITE, weight="bold", parent=d, z=0.1)
clip.text("the old pages, LSN 1000, and no log record yet", -3.3, -0.18, 0.2, AMBER, weight="medium", parent=d, z=0.1)
d.show(t5 + 0.7)
clip.finish(hold=1.9)
