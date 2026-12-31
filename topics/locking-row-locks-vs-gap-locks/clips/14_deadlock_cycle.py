"""14 · A deadlock: A holds row 1 and wants row 2, B holds row 2 and wants row 1.

Article: "Deadlocks" (the figure; statements of the widget's deadlock case).
"""
from lockview import *

clip = Clip("14_deadlock_cycle", "a deadlock", number=14)
A = Strip(clip, "A", 3.3).show(0.15)
B = Strip(clip, "B", 2.7).show(0.25)

CX, CY, DX, DY = 0.0, -0.75, 4.9, 1.75


def node(x, y, title, sub, t):
    g = clip.box(2.9, 1.05, PANEL, LINE, 0.03, x=x, y=y, radius=0.12)
    if title.startswith("session"):
        clip.text(title, 0, 0, 0.32, WHITE, "center", "bold", z=0.1, parent=g)
    else:
        clip.text(title, 0, 0.18, 0.3, WHITE, "center", "bold", z=0.1, parent=g)
        clip.text(sub, 0, -0.22, 0.21, MUTED, "center", z=0.1, parent=g)
    g.pop(t, sfx="pop")
    return g


sA = node(-DX, CY, "session A", "", 0.3)
sB = node(DX, CY, "session B", "", 0.4)
r1 = node(CX, CY + DY, "row 1", "atom eve", 0.5)
r2 = node(CX, CY - DY, "row 2", "invincible", 0.6)

a1 = A.run(0.9, "UPDATE accounts SET balance = balance - 10 WHERE id = 1")
t1 = a1.t_done + 0.1
a1.result(t1 + 0.2, "holds row 1")
b1 = B.run(t1 + 0.7, "UPDATE accounts SET balance = balance - 20 WHERE id = 2")
t2 = b1.t_done + 0.1
b1.result(t2 + 0.2, "holds row 2")
a2 = A.run(t2 + 1.1, "UPDATE accounts SET balance = balance + 10 WHERE id = 2")
t3 = a2.t_done + 0.1
b2 = B.run(t3 + 0.9, "UPDATE accounts SET balance = balance + 20 WHERE id = 1")
t4 = b2.t_done + 0.1
end = t4 + 5.0
clip.steps([
    (t1 - 0.5, "A updates row 1 and holds its lock"),
    (t2 - 0.6, "B updates row 2 and holds that one"),
    (t3 - 0.6, "A wants row 2 next: it waits for B"),
    (t4 - 0.6, "B wants row 1: it waits for A"),
    (t4 + 1.0, "a cycle of waits: neither can ever wake the other"),
])


def edge(p0, p1, h0, h1, color, body, lx, ly, t, align):
    a = clip.arrow(p0, p1, h0, h1, color=color, width=0.055, head=0.2)
    a.draw(t, 0.5)
    l = clip.text(body, lx, ly, 0.24, color, align, "bold")
    l.rise(t + 0.25)
    return a, l


# each arrow follows the wait: session -> row it wants, row -> session that holds it
h = 1.45
e1 = edge((CX - h, CY + DY), (-DX, CY + 0.53), (-1.8, 0), (0, 0.7), HELD, "held by A", -4.2, CY + DY + 0.12, t1 + 0.1, "right")
e2 = edge((CX + h, CY - DY), (DX, CY - 0.53), (1.8, 0), (0, -0.7), HELD, "held by B", 4.2, CY - DY - 0.12, t2 + 0.1, "left")
e3 = edge((-DX, CY - 0.53), (CX - h, CY - DY), (0, -0.7), (-1.8, 0), WAIT, "A waits", -4.2, CY - DY - 0.12, t3 + 0.1, "right")
a2.wait(t3 + 0.1, end, body="waits for B")
e4 = edge((DX, CY + 0.53), (CX + h, CY + DY), (0, 0.7), (1.8, 0), WAIT, "B waits", 4.2, CY + DY + 0.12, t4 + 0.1, "left")
b2.wait(t4 + 0.1, end)

# follow the waits round the cycle
tk = t4 + 1.3
for n in range(2):
    for i, g in enumerate((sA, r2, sB, r1)):
        g.kids[1].tint(tk, RED, 0.12)
        clip.sfx(tk, "tick")
        if n == 0:
            g.kids[1].tint(tk + 0.35, LINE, 0.25)
        tk += 0.26
dl = clip.pill("deadlock", CX, CY, 0.42, RED, BG)
dl.pop(tk + 0.05, sfx="error")

clip.finish(end=end)
