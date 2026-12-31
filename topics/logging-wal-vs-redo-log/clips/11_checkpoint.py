"""11 · A checkpoint: three marks on the log, and what recovery replays, skips and never sees.

Article: "Checkpoints" and its figure. PostgreSQL's records and LSNs from the widget (update id 2, commit, checkpoint,
update id 1, commit), then one insert that is not flushed.
"""
from animkit import *
from logview import *

clip = Clip("11_checkpoint", "checkpoints", number=11)
log = LogStrip(clip, -7.2, 1.75, 14.4, title="WAL", title_dy=1.1, lsn_size=0.2)
log.add(1680, "Heap / HOT_UPDATE", w=2.3)
log.add(1712, "Transaction / COMMIT", w=2.4)
log.show(0.2)
log.flush_mark(0.4, 1712)
for k in (1680, 1712):
    log.paint(0.65, k, GREEN, 0.05)
log.ckpt_mark(0.5, 1000)
t1, t2, t3, t4, t5 = 0.7, 2.7, 5.7, 7.8, 9.9
clip.steps([
    (t1, "if the log only grew, recovery would replay the whole history"),
    (t2, "a checkpoint writes the dirty pages, then moves the start point"),
    (t3, "new changes follow. The last record isn't flushed yet"),
    (t4, "the power fails: records past the flushed LSN are lost"),
    (t5, "recovery replays only from the checkpoint to the flushed LSN"),
])

mem = card(clip, -7.18, -2.2, "heap page 0", "in memory", 1680, w=6.2, h=1.0)
disk = card(clip, 0.98, -2.2, "heap page 0", "on disk", 1000, w=6.2, h=1.0)
mem.show(0.4)
disk.show(0.5)
mem.edge.tint(0.95, RED, 0.2)

# 2. checkpoint
a = clip.arrow((-0.75, -2.2), (0.75, -2.2), color=GREEN, width=0.06, head=0.2)
a.draw(t2 + 0.3, 0.35)
te = fly(clip, t2 + 0.5, (mem.x, mem.y), (disk.x, disk.y), 6.2, 1.0, dur=0.6)
disk.lsn.swap(te, "LSN 1680", BLUE)
disk.edge.tint(te, GREEN, 0.3)
mem.edge.tint(te, GREEN, 0.3)
log.add(1808, "CHECKPOINT_ONLINE", w=2.3, t=t2 + 1.4, sub="redo 1712")
log.flush(t2 + 1.8, 1808, 0.35, sfx=None)
log.checkpoint(t2 + 2.2, 1712, 0.6)
a.fade(t3 - 0.1, 0.0, 0.3)

# 3. new changes
log.add(2488, "Heap / HOT_UPDATE", w=2.3, t=t3 + 0.2)
log.add(2520, "Transaction / COMMIT", w=2.4, t=t3 + 0.6)
mem.lsn = mem.lsn.swap(t3 + 0.45, "LSN 2488", BLUE)
mem.edge.tint(t3 + 0.5, RED, 0.2)
log.flush(t3 + 0.95, 2520, 0.45, sfx=None)
log.add(2584, "Heap / INSERT", w=1.6, t=t3 + 1.5)
mem.lsn = mem.lsn.swap(t3 + 1.75, "LSN 2584", BLUE)

# 4. crash
crash(clip, t4 + 0.1, mem.x, mem.y, 6.2, 1.0, label=None, hold=1.4)
for l in mem.leaves()[2:]:
    l.fade(t4 + 0.3, 0.0, 0.3)
mem.edge.tint(t4 + 0.4, DIM, 0.3)
log.lose(t4 + 0.4, 2584)
gone = clip.text("memory is gone", mem.x, mem.y, 0.24, DIM, "center", "medium", z=Z_FX)
gone.rise(t4 + 1.9)
BY = 0.02


def zone(t, k0, k1, body, color):
    x0, x1 = (log.pos[k0] if k0 else log.x + 0.05), log.pos[k1]
    b = clip.bracket(x0 + 0.04, x1 - 0.04, BY, body, color, up=False, size=0.21)
    b.show(t)
    clip.sfx(t, "note")


zone(t4 + 1.0, 2520, 2584, "lost", RED)

# 5. replay
zone(t5 + 0.2, None, 1712, "not needed", MUTED)
zone(t5 + 0.5, 1712, 2520, "replayed after a crash", GREEN)
for i, k in enumerate((1808, 2488, 2520)):
    clip.sfx(t5 + 0.8 + 0.4 * i, "tick")
    log.recs[k]["hl"].fade(t5 + 0.8 + 0.4 * i, 0.22, 0.12).fade(t5 + 1.05 + 0.4 * i, 0.05, 0.3)
clip.finish(hold=1.9)
