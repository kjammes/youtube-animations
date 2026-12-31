"""15 · Who finds the deadlock, when, and who gives up: InnoDB checks at once and
rolls back the cheapest, PostgreSQL waits deadlock_timeout and the checking
session aborts itself.

Article: "Deadlocks" (the table and the text after it).
"""
from lockview import *

clip = Clip("15_deadlock_detection", "how each engine ends it", number=15)
engines(clip, 0.15, y=3.2, size=0.38)
T0 = 1.6                          # B's request closes the cycle
tI = T0 + 0.9                     # InnoDB
tP = T0 + 5.0                     # PostgreSQL: the timer runs out
clip.steps([
    (0.5, "A already waits for B. Now B's request closes the cycle"),
    (tI - 0.2, "InnoDB checks at once, whenever a lock request has to wait"),
    (tI + 1.7, "it rolls back the cheapest: fewest rows changed and locked"),
    (tI + 3.3, "PostgreSQL waits deadlock_timeout first, 1 second by default"),
    (tP + 0.4, "then the session that runs the check aborts itself"),
    (tP + 2.4, "either way one transaction has to retry, the other goes on"),
])


class Cycle:
    """Sessions A and B, each waiting for the other, in one half of the frame."""

    def __init__(self, cx, y=1.75):
        self.cx, self.y = cx, y
        self.a = self.node("A", cx - 1.9)
        self.b = self.node("B", cx + 1.9)
        k = dict(color=WAIT, width=0.05, head=0.18)
        self.ab = clip.arrow((cx - 1.35, y + 0.2), (cx + 1.35, y + 0.2), (0.7, 0.5), (-0.7, 0.5), **k)
        self.ba = clip.arrow((cx + 1.35, y - 0.2), (cx - 1.35, y - 0.2), (-0.7, -0.5), (0.7, -0.5), **k)
        self.a.pop(0.4)
        self.b.pop(0.5)
        self.ab.draw(0.8, 0.45)
        self.ba.draw(T0, 0.45)

    def node(self, who, x):
        g = Group(clip, x, self.y, Z_FX, name="node " + who)
        clip.disc(0.46, PANEL_HI, z=0, parent=g)
        g.edge = clip.outline(0.92, 0.92, MUTED, 0.035, z=0.01, parent=g, radius=0.46)
        g.letter = clip.text(who, 0, 0, 0.46, WHITE, "center", "heavy", z=0.02, parent=g)
        return g

    def found(self, t):
        """The check follows the waits: A, B, A."""
        for k, i in enumerate((self.a.edge, self.ab, self.b.edge, self.ba)):
            i.tint(t + 0.14 * k, RED, 0.12)
            clip.sfx(t + 0.14 * k, "tick")

    def abort(self, t, how):
        """B gives up, A gets its lock."""
        self.a.edge.tint(t, HELD, 0.25)
        for ar in (self.ab, self.ba):
            ar.fade(t, 0.0, 0.3)
        g = self.b
        g.letter.tint(t, RED, 0.25)
        clip.pill(how, g.x, self.y - 0.8, 0.22, RED, BG).pop(t + 0.05, sfx="error")
        p = clip.pill("goes on", self.a.x, self.y - 0.8, 0.22, GREEN, BG)
        p.pop(t + 0.5, sfx="confirm")


def timer(x0, label, t):
    """A 0 to 1 s axis at y -0.2."""
    w = 5.6
    clip.text(label, x0, 0.45, 0.24, WHITE, weight="bold").rise(t)
    tr = clip.rect(w, 0.2, LINE, x=x0, y=-0.05, z=Z_PANEL, anchor="left", radius=0.1)
    tr.show(t)
    clip.text("0", x0, -0.38, 0.2, MUTED).show(t)
    clip.text("1 s", x0 + w, -0.38, 0.2, MUTED, "right").show(t)
    return x0, w


L, R = Cycle(L_CX - 0.4), Cycle(R_CX - 0.1)
lx, w = timer(L_X0 + 0.1, "time before the check", 0.9)
rx, w = timer(R_X0 + 0.1, "time before the check", 1.0)

# InnoDB: no timer
d = clip.disc(0.17, WHITE, x=rx + 0.1, y=-0.05, z=Z_FX)
d.pop(tI, sfx="tick")
z0 = clip.pill("checked at once", rx + 0.4, -0.05, 0.24, WHITE, BG, align="left")
z0.pop(tI + 0.1)
R.found(tI + 0.2)
# the cost of each transaction, as rows changed and locked
cy = -1.15
clip.text("rows changed and locked", rx, cy, 0.22, MUTED).rise(tI + 1.5)
for j, (who, n) in enumerate((("A", 5), ("B", 2))):
    y = cy - 0.45 - 0.42 * j
    clip.text(who, rx, y, 0.26, WHITE, weight="heavy").show(tI + 1.6)
    for k in range(n):
        c = clip.rect(0.42, 0.26, RED if who == "B" else MUTED, x=rx + 0.6 + 0.52 * k, y=y, z=Z_FX, radius=0.05)
        c.pop(tI + 1.7 + 0.07 * k + 0.1 * j)
R.abort(tI + 2.5, "rolled back")
clip.text("ERROR 1213 (40001): Deadlock found", rx, -2.65, 0.27, RED, weight="bold").rise(tI + 2.7)
clip.text("B is already rolled back, as a whole", rx, -3.08, 0.22, MUTED).rise(tI + 2.9)

# PostgreSQL: the timer runs from the moment B starts to wait
bar = clip.rect(w, 0.2, WAIT, x=lx, y=-0.05, z=Z_FX, anchor="left", radius=0.1)
bar.set_scale_now(0.001, 1.0)
bar.fade(T0 + 0.3, 1.0, 0.05)
bar.scale_x(T0 + 0.3, 1.0, tP - T0 - 0.3, "linear")
n = clip.text("deadlock_timeout", lx + w / 2, -0.38, 0.2, WAIT, "center", "medium")
n.show(tI + 3.4)
c1 = clip.text("B runs the check and finds the cycle", lx, -1.6, 0.24, WHITE, weight="bold")
c1.rise(tP + 0.1, sfx="note")
L.found(tP + 0.2)
L.abort(tP + 1.2, "aborted")
clip.text("ERROR: deadlock detected", lx, -2.65, 0.27, RED, weight="bold").rise(tP + 1.4)
clip.text("B holds nothing, and stays failed until ROLLBACK", lx, -3.08, 0.22, MUTED).rise(tP + 1.6)

clip.finish(end=tP + 5.0)
