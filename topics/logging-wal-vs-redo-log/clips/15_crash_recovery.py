"""15 · Crash recovery: read the log from the checkpoint, compare each record with the page LSN, apply or skip.

Article: "Crash recovery". InnoDB's records from the widget: the update of id 2 and its commit (1048, 1128, 1160).
The PRIMARY page reached disk before the crash, the undo page did not.
"""
from animkit import *
from logview import *

clip = Clip("15_crash_recovery", "crash recovery", number=15)
log = LogStrip(clip, -7.2, 2.0, 14.4, title="redo log on disk", title_dy=1.0, size=0.22, lsn_size=0.21)
RW = 4.45
log.add(1048, "undo page: undo record U1", w=RW)
log.add(1128, "PRIMARY page: balance 200 to 250", w=RW)
log.add(1160, "undo page: trx 751 committed", w=RW)
log.show(0.2)
for k in (1048, 1128, 1160):
    log.paint(0.45, k, GREEN, 0.05)
start = clip.text("checkpoint: start here", -7.12, 1.05, 0.2, BLUE, weight="bold")
S = dict(row_h=0.42, width=6.9)
UC = [("entry", 7, "left"), ("txn", 4, "right"), ("kind", 10, "left"), ("row", 5, "left"), ("old", 12, "left")]
undo = Page(clip, -7.18, -0.75, UC, [], lsn=1000, title="undo page", capacity=3, size=0.23, **S)
prim = Page(clip, 0.28, -0.75, PRIM_COLS, [PRIM_ROWS[0], (2, [2, 751, "invincible", 250]), PRIM_ROWS[2]], lsn=1128,
            title="PRIMARY leaf page", capacity=3, size=0.25, **S)
undo.show(0.35)
prim.show(0.45)
start.rise(1.2)
clip.sfx(1.2, "note")
t1, t2, t3, t4, t5 = 0.7, 2.7, 5.1, 7.4, 9.9
clip.steps([
    (t1, "restart: read the log in order, from the checkpoint to its end"),
    (t2, "the page is at 1000, before record 1048: apply the change"),
    (t3, "this page is already at 1128: it has the change, so skip"),
    (t4, "the undo page is at 1048, before record 1160: apply"),
    (t5, "another crash? Start again: records already applied are skipped"),
])


def visit(t, k, page, page_lsn, apply):
    r = log.recs[k]
    clip.sfx(t, "tick")
    r["edge"].tint(t, WHITE, 0.15)
    page.lsn.tint(t + 0.3, WHITE, 0.15)
    x, y = page.lsn_xy()
    a = clip.arrow((r["x"], 1.03), (page.cx, page.y0 + 0.58), (0, -0.4), (0, 0.4), color=GREEN if apply else MUTED)
    a.draw(t + 0.2, 0.4)
    p = clip.pill("page LSN %d: %s" % (page_lsn, "apply" if apply else "skip"), r["x"], 1.25, 0.21,
                  GREEN if apply else MUTED, BG)
    p.pop(t + 0.55, sfx="confirm" if apply else "pop")
    return a, p


# 1048
start.hide(t2 - 0.1, 0.2)
a, p1 = visit(t2 + 0.1, 1048, undo, 1000, True)
undo.add("h", ["header", 751, "active", "", ""], t=t2 + 1.0)
undo.add("U1", ["U1", 751, "update", "id 2", "balance 200"], t=t2 + 1.15)
undo.set_lsn(t2 + 1.3, 1048)
log.recs[1048]["edge"].tint(t3 - 0.2, GREEN, 0.2)
a.unwind(t3 - 0.35)
# 1128
a, p2 = visit(t3 + 0.1, 1128, prim, 1128, False)
prim.flash(t3 + 0.9, 2, GREEN, 0.05, hold=0.7)
prim.lsn.tint(t3 + 1.8, BLUE, 0.2)
log.recs[1128]["edge"].tint(t4 - 0.2, GREEN, 0.2)
a.unwind(t4 - 0.35)
# 1160
a, p3 = visit(t4 + 0.1, 1160, undo, 1048, True)
undo.set(t4 + 1.0, "h", "kind", "committed", GREEN)
undo.set_lsn(t4 + 1.2, 1160)
log.recs[1160]["edge"].tint(t5 - 0.2, GREEN, 0.2)
a.unwind(t5 - 0.35)
# again
for i, (k, p) in enumerate(((1048, p1), (1128, p2), (1160, p3))):
    t = t5 + 0.3 + 0.45 * i
    clip.sfx(t, "tick")
    e = log.recs[k]["edge"]
    e.tint(t, WHITE, 0.12).tint(t + 0.3, GREEN, 0.2)
    p.hide(t, 0.12)
    q = clip.pill("page LSN %d: skip" % (1128 if k == 1128 else 1160), log.recs[k]["x"], 1.25, 0.21, MUTED, BG)
    q.pop(t + 0.1, sfx=None)
clip.note(t5 + 1.7, "PostgreSQL works the same way, but a record with a full page image replaces the page", 0, -3.15, 0.21, MUTED, "center")
clip.finish(hold=2.0)
