"""16 · An uncommitted insert reached disk: PostgreSQL leaves it invisible, InnoDB rolls it back with undo.

Article: "Uncommitted changes" (after "update 2, commit, insert 4, write pages, crash"). LSNs from the widget.
"""
from animkit import *
from dbviews import engines, L_X0, R_X0
from logview import *

clip = Clip("16_uncommitted_changes", "changes that never committed", number=16)
engines(clip, 0.15)
K = dict(h=0.5, title_dy=0.65)
wal = LogStrip(clip, L_X0, 2.05, 7.15, title="WAL", start=1680, axis=False, **K)
red = LogStrip(clip, R_X0, 2.05, 7.15, title="redo log", start=1128, axis=False, **K)
wal.add(1712, "COMMIT 751", w=2.2)
wal.add(1776, "INSERT, xid 752", w=2.6)
red.add(1160, "trx 751 committed", w=2.1)
red.add(1208, "undo: trx 752", w=1.8)
red.add(1264, "insert id 4", w=1.7)
wal.show(0.2)
red.show(0.3)
for s in (wal, red):
    for k in s.recs:
        s.paint(0.5, k, GREEN, 0.05)

S = dict(size=0.22, row_h=0.33, width=7.1)
hp = Page(clip, L_X0 + 0.02, 0.72, HEAP_COLS,
          HEAP_ROWS[:1] + [(2, [2, 750, 751, 2, "invincible", 200]), HEAP_ROWS[2], (4, [4, 751, 0, 2, "invincible", 250]),
                           (5, [5, 752, 0, 4, "rex splode", 400])], lsn=1776, title="heap page 0", where="after redo", capacity=5, **S)
pp = Page(clip, R_X0 + 0.02, 0.72, PRIM_COLS,
          [PRIM_ROWS[0], (2, [2, 751, "invincible", 250]), PRIM_ROWS[2], (4, [4, 752, "rex splode", 400])], lsn=1264,
          title="PRIMARY leaf page", where="after redo", capacity=4, **S)
up = Page(clip, R_X0 + 0.02, -1.78, UNDO_COLS, [("h", ["header", 752, "active", "", ""]), ("U2", ["U2", 752, "insert", "id 4", "-"])],
          lsn=1208, title="undo page", where="after redo", capacity=2, size=0.2, row_h=0.32, width=7.1)
hp.tint_row(0.9, 2, MUTED, 0.01)
for i, o in enumerate((hp, pp, up)):
    o.show(0.35 + 0.1 * i)

t1, t2, t3, t4, t5 = 0.7, 2.8, 5.0, 7.3, 10.0
clip.steps([
    (t1, "Rex Splode's row reached disk before the crash"),
    (t2, "the log has the insert, but no commit for 752"),
    (t3, "PostgreSQL undoes nothing: the row is simply never visible"),
    (t4, "InnoDB finds 752 still active and reverses its undo records"),
    (t5, "both read the same rows. The dead tuple waits for VACUUM"),
])
hp.flash(t1 + 0.6, 5, hold=0.7)
pp.flash(t1 + 0.7, 4, hold=0.7)
clip.sfx(t1 + 0.6, "mark")

for s in (wal, red):
    x = s.cur + 0.12
    q = clip.text("no commit", (s.cur + s.x + s.w) / 2, s.y, 0.2, RED, "center", "bold", z=Z_FX)
    q.rise(t2 + 0.6, 0.1, 0.3, sfx="error" if s is wal else None)
wal.paint(t2 + 0.3, 1776, RED)
red.paint(t2 + 0.3, 1208, RED)
red.paint(t2 + 0.3, 1264, RED)

# PostgreSQL
hp.set(t3 + 0.3, 5, "xmin", 752, AMBER)
hp.tint_row(t3 + 0.6, 5, AMBER, 0.4, cols=["lp", "xmax", "id", "owner", "balance"])
hp.mark(t3 + 0.6, 5, AMBER, 0.05)
inv = clip.pill("invisible to every query", L_X0 + 7.1, -1.75, 0.21, AMBER, BG, align="right")
inv.pop(t3 + 0.9)
clip.note(t3 + 1.1, "no undo step", L_X0 + 0.05, -1.75, 0.22, MUTED)

# InnoDB
up.mark(t4 + 0.2, "h", RED, 0.06)
up.rows["h"]["cells"][2].tint(t4 + 0.3, RED, 0.2)
up.unmark(t4 + 0.9, "h")
up.mark(t4 + 0.9, "U2", RED, 0.06)
pp.mark(t4 + 1.1, 4, RED, 0.06)
pp.strike(t4 + 1.3, 4, RED)
pp.remove(t4 + 1.8, 4)
up.remove(t4 + 2.0, "U2")
up.remove(t4 + 2.2, "h", close_gap=False)
for p in (pp, up):                    # the rollback is logged like any change, so the old page LSNs no longer hold
    p.lsn.hide(t4 + 1.8, 0.2)
    p.note.swap(t4 + 2.0, "after the rollback, which is logged too", MUTED, sfx=None)

for x0 in (L_X0, R_X0):
    p = clip.pill("a query reads: 1 atom eve 100 · 2 invincible 250 · 3 omni-man 300", x0 + 3.57, -3.2, 0.2, GREEN, BG)
    p.pop(t5 + 0.3 + (0.12 if x0 > 0 else 0), sfx="confirm")
clip.finish(hold=2.2)
