"""07 · Commit is a log flush: a commit record, an fsync, then the client gets its answer. No page is written.

Article: "Commit is a log flush". The update of id 2 is in the log buffer; LSNs from the widget (1712 and 1160).
"""
from animkit import *
from dbviews import engines, L_X0, R_X0
from logview import *

clip = Clip("07_commit_is_a_flush", "commit is a log flush", number=7)
engines(clip, 0.15, y=2.5, bottom=-3.45)
K = dict(h=0.54, title_dy=0.98)
wal = LogStrip(clip, L_X0, 0.95, 7.15, title="WAL", **K)
red = LogStrip(clip, R_X0, 0.95, 7.15, title="redo log", **K)
wal.add(1680, "Heap / HOT_UPDATE", w=2.5)
red.add(1048, "mtr: undo", w=1.4)
red.add(1128, "mtr: PRIMARY", w=1.6)
C = [("id", 2, "right"), ("owner", 12, "left"), ("balance", 8, "right")]
S = dict(size=0.22, row_h=0.36, width=3.15)
pages = []
for x0, name, lsn in ((L_X0, "heap page 0", 1680), (R_X0, "PRIMARY leaf", 1128)):
    new = [ROWS[0], (2, [2, "invincible", 250]), ROWS[2]]
    m = Page(clip, x0 + 0.02, -0.55, C, new, lsn=lsn, title="memory", **S)
    d = Page(clip, x0 + 3.95, -0.55, C, ROWS, lsn=1000, title="disk", **S)
    pages.append((m, d))
wal.show(0.3)
red.show(0.4)
for m, d in pages:
    m.show(0.5)
    d.show(0.6)
    m.dirty(0.9, sfx=None)
    d.rows[2]["cells"][2].tint(1.1, AMBER, 0.2)
wal.flush_mark(0.9)
red.flush_mark(0.95)

sql = clip.sql(1.0, "COMMIT;", prompt="sql>")
t1 = sql.t_done + 0.2
t2, t3, t4, t5 = t1 + 2.1, t1 + 4.2, t1 + 6.3, t1 + 8.5
clip.steps([
    (t1, "COMMIT adds one more record to the log buffer"),
    (t2, "the log is flushed up to that record, with an fsync"),
    (t3, "only now does the client get its answer"),
    (t4, "no data page was written: the disk still has balance 200"),
    (t5, "a commit forces only the log to disk. The term is no-force"),
])
waits, dones = [], []
for x0 in (L_X0, R_X0):
    waits.append(clip.pill("client waits …", x0 + 3.57, -2.85, 0.24, PANEL_HI, MUTED))
    dones.append(clip.pill("client: COMMIT ✓", x0 + 3.57, -2.85, 0.24, GREEN, BG))
wal.add(1712, "Transaction / COMMIT", w=2.5, t=t1 + 0.4)
red.add(1160, "mtr: trx 751 committed", w=2.4, t=t1 + 0.6)
for i, w in enumerate(waits):
    w.pop(t1 + 1.0 + 0.15 * i)
wal.flush(t2 + 0.4, 1712, 0.8)
red.flush(t2 + 0.7, 1160, 0.8, sfx=None)
for i, (w, d) in enumerate(zip(waits, dones)):
    w.hide(t3 + 0.2 + 0.2 * i, 0.15)
    d.pop(t3 + 0.25 + 0.2 * i, sfx="confirm")
for i, (m, d) in enumerate(pages):
    d.mark(t4 + 0.3 + 0.15 * i, 2, AMBER, 0.05)
    m.pill.scale(t4 + 0.4 + 0.15 * i, 1.25, 0.25).scale(t4 + 0.8 + 0.15 * i, 1.0, 0.3)
clip.finish(hold=2.0)
