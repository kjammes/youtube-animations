"""08 · Trading durability for speed: a commit that does not wait for the flush can be lost, but nothing is corrupted.

Article: the settings table in "Commit is a log flush" (synchronous_commit, innodb_flush_log_at_trx_commit) and the
paragraph after it.
"""
from animkit import *
from logview import *

clip = Clip("08_durability_settings", "when commit doesn't wait", number=8)
rows = []
for y, head, a, b in ((1.55, "default", "synchronous_commit = on", "innodb_flush_log_at_trx_commit = 1"),
                      (-1.4, "weaker", "synchronous_commit = off", "innodb_flush_log_at_trx_commit = 2 or 0")):
    s = LogStrip(clip, -7.2, y, 14.4, numbers=False, axis=False)
    h = clip.text(head, -7.18, y + 1.25, 0.28, WHITE, weight="bold")
    h.show(0.3)
    n = clip.text("PostgreSQL: %s     InnoDB: %s" % (a, b), -5.95, y + 1.25, 0.2, MUTED)
    n.show(0.4)
    s.show(0.3)
    s.flush_mark(0.6, word="on disk")
    rows.append(s)
top, bot = rows
t1, t2, t3, t4, t5 = 0.7, 3.4, 6.3, 8.2, 10.4
clip.steps([
    (t1, "default: every commit waits for the log flush"),
    (t2, "weaker: commit returns first, the flush follows a bit later"),
    (t3, "the power fails"),
    (t4, "the weaker setting loses the commits after the last flush"),
    (t5, "the log on disk is still in order, so nothing is corrupted"),
])
ticks = {0: [], 1: []}
for i in range(6):
    t = 1.0 + 0.82 * i
    k = i + 1
    for j, s in enumerate(rows):
        s.add(k, "commit %d" % k, w=1.85, t=t)
        tk = clip.text("client ✓", s.recs[k]["x"], s.y - 0.62, 0.2, GREEN, "center", "bold")
        ticks[j].append(tk)
    top.flush(t + 0.3, k, 0.22, sfx=None)
    clip.sfx(t + 0.3, "tick")
    ticks[0][i].rise(t + 0.55, 0.1, 0.2)
    ticks[1][i].rise(t + 0.2, 0.1, 0.2)
    if k in (2, 4):
        bot.flush(t + 0.55, k, 0.25, sfx=None)

crash(clip, t3 + 0.1, 0, 0.0, 15.0, 6.4, hold=1.3, at=(6.2, 0.25))
for k in (5, 6):
    bot.lose(t4 + 0.1, k)
    ticks[1][k - 1].tint(t4 + 0.2, RED, 0.2)
    x = clip.text("lost", bot.recs[k]["x"], bot.y, 0.24, RED, "center", "bold", z=Z_FX)
    x.rise(t4 + 0.7)
r0 = clip.pill("0 lost", 5.95, top.y, 0.24, GREEN, BG)
r1 = clip.pill("2 lost", 5.95, bot.y, 0.24, RED, BG)
r0.pop(t4 + 0.9, sfx="confirm")
r1.pop(t4 + 1.1, sfx="error")
br = clip.bracket(bot.pos[1000], bot.pos[4], bot.y - 1.05, "recovery finds commits 1 to 4, complete and in order", GREEN, up=False, size=0.22)
br.show(t5 + 0.3)
clip.sfx(t5 + 0.3, "note")
clip.finish(hold=2.3)
