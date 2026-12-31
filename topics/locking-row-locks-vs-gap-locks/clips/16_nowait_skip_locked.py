"""16 · Not waiting: NOWAIT fails at once, SKIP LOCKED turns a table into a job
queue for several workers.

Article: "Waiting, and not waiting".
"""
from lockview import *

clip = Clip("16_nowait_skip_locked", "not waiting: NOWAIT, SKIP LOCKED", number=16)
level(clip, 0.2, "the same syntax in both databases")
BASE = "SELECT * FROM jobs ORDER BY id LIMIT 1 FOR UPDATE"
TOP = 3.05
bx = clip.box(14.8, 0.72, PANEL, LINE, 0.025, x=0, y=TOP, radius=0.1)
bx.show(0.15)


def stmt(t, body, col=0):
    s = Stmt(clip, -7.1 + col * clip.ADV * 0.34, TOP, body, 0.34, -7.34, 14.68, 0.6, 7.1, TOP, "right")
    return s.type(t)


N, W = 7, 1.75
JY = 0.95
jx = {i: -7.4 + W / 2 + 0.08 + (i - 1) * 2.1 for i in range(1, N + 1)}
clip.text("jobs", -7.38, JY + 0.92, 0.28, WHITE, weight="bold").show(0.3)
jobs = {}
for i in range(1, N + 1):
    g = jobs[i] = clip.box(W, 1.0, PANEL, LINE, 0.03, x=jx[i], y=JY, radius=0.1)
    clip.text("job %d" % i, 0, 0, 0.28, WHITE, "center", "bold", z=0.1, parent=g)
    g.rise(0.3 + 0.06 * i)

WY = {1: -0.65, 2: -1.65, 3: -2.65}
for k in WY:                       # one track per worker
    clip.rect(14.62, 0.8, PANEL, x=-7.31, y=WY[k], z=Z_BG + 0.6, anchor="left", radius=0.1).show(0.5 + 0.1 * k)


class Worker:
    def __init__(self, k, t):
        self.k, self.y = k, WY[k]
        self.g = Group(clip, jx[1], self.y, Z_FX, name="worker %d" % k)
        clip.disc(0.32, LINE, z=0, parent=self.g)
        self.edge = clip.outline(0.64, 0.64, MUTED, 0.03, z=0.01, parent=self.g, radius=0.32)
        clip.text("W%d" % k, 0, 0, 0.26, WHITE, "center", "heavy", z=0.02, parent=self.g)
        self.g.pop(t)
        self.lab = None
        self.at = 1

    def say(self, t, body, color):
        if self.lab is not None:
            self.lab.fade(t, 0.0, 0.15)
        self.lab = clip.text(body, self.g.x + 0.5, self.y, 0.24, color, "left", "bold")
        self.lab.fade(t + 0.1, 1.0, 0.2)
        self.edge.tint(t, color, 0.2)

    def quiet(self, t):
        self.lab.fade(t, 0.0, 0.15)
        self.lab = None
        self.edge.tint(t, MUTED, 0.2)

    def go(self, t, job, step=0.26):
        """Hop from job to job; every hop skips a locked one. Returns the arrival time."""
        while self.at < job:
            self.at += 1
            clip.sfx(t, "tick")
            self.g.move(t, x=jx[self.at], dur=step, ease="inout")
            t += step + 0.06
        return t

    def take(self, t, job):
        self.sp = Span(clip, jx[job] - W / 2 - 0.05, jx[job] + W / 2 + 0.05, JY, 1.1, HELD)
        self.sp.show(t)
        self.pk = padlock(clip, jx[job] + W / 2 - 0.22, JY + 0.28, 0.22)
        self.pk.pop(t + 0.1, sfx=None)
        self.say(t, "job %d" % job, HELD)


s1 = stmt(0.8, BASE)
t = s1.t_done
w1, w2, w3 = Worker(1, 0.9), Worker(2, 1.1), Worker(3, 1.3)
t2 = t + 2.6
s2 = stmt(t2, "NOWAIT", len(BASE) + 1)
e2 = s2.t_done
t3 = e2 + 2.1
s2.clear(t3 - 0.2)
s3 = stmt(t3, "SKIP LOCKED", len(BASE) + 1)
e3 = s3.t_done
clip.steps([
    (0.5, "three workers want the first job in the table"),
    (t + 0.5, "FOR UPDATE: worker 1 locks job 1, the others queue behind it"),
    (e2 - 0.4, "NOWAIT: a locked row is an error at once, no waiting"),
    (e3 - 0.3, "SKIP LOCKED: pass over locked rows, take the next free one"),
    (e3 + 2.5, "every worker gets a different job, nobody waits"),
])

w1.take(t + 0.1, 1)
w2.say(t + 0.6, "waits", WAIT)
w3.say(t + 0.8, "waits", WAIT)
clip.sfx(t + 0.6, "mark")
w2.say(e2 + 0.1, "error", ERR)
w3.say(e2 + 0.25, "error", ERR)
clip.sfx(e2 + 0.1, "error")
w2.quiet(t3)
w3.quiet(t3)

a2 = w2.go(e3 + 0.15, 2)
w2.take(a2, 2)
a3 = w3.go(a2 + 0.35, 3)
w3.take(a3, 3)
# worker 1 finishes and comes back for more
f = a3 + 0.8
clip.sfx(f, "vanish")
w1.sp.hide(f)
w1.pk.unlock(f)
jobs[1].fade(f, 0.18, 0.3)
w1.quiet(f)
a1 = w1.go(f + 0.4, 4)
w1.take(a1, 4)

clip.finish(hold=2.2)
