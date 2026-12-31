"""09 · Group commit: three commits, three fsyncs, or one fsync for all three.

Article: "Group commit" and its timeline figure (idealised).
"""
from animkit import *
from logview import *

clip = Clip("09_group_commit", "group commit", number=9)
X0, FS = -5.6, 3.3                  # time zero; length of one fsync
V = 3.0                             # units per authored second


def panel(y, title, starts, t0, group):
    """Three lanes. starts = when each transaction's fsync starts (units); the commit records arrive at 0, .45, .9."""
    g = clip.box(14.8, 3.15, PANEL, LINE, 0.025, x=0, y=y, radius=0.12)
    clip.text(title, -7.15, 1.27, 0.26, WHITE, weight="bold", parent=g, z=0.1)
    clip.text("time →", 7.1, 1.27, 0.19, MUTED, "right", parent=g, z=0.1)
    g.show(0.3)
    ys = [y + 0.6 - 0.78 * i for i in range(3)]
    for i, ly in enumerate(ys):
        clip.text("T%d" % (i + 1), -6.95, ly, 0.27, WHITE, weight="bold", z=Z_FX).show(0.45)
        clip.bar(12.6, 0.02, LINE, x=X0, y=ly, z=Z_ROW).show(0.45)
    for i, ly in enumerate(ys):
        arr = 0.45 * i
        d = clip.disc(0.13, WHITE, x=X0 + arr, y=ly, z=Z_FX + 0.1)
        d.pop(t0 + arr / V, 0.25)
        wait = max(0.02, starts[i] - arr)
        w = clip.bar(wait, 0.07, MUTED, x=X0 + arr, y=ly, z=Z_TEXT)
        w.obj.scale.x = 0.001
        w.show(t0 + arr / V, 0.02)
        w.scale_x(t0 + arr / V, 1.0, wait / V, "linear")
        done = t0 + (starts[i] + FS) / V
        if group and i:
            continue
        top, bot = (ys[0], ys[2]) if group else (ly, ly)
        h = top - bot + 0.46
        b = clip.bar(FS, h, RED, x=X0 + starts[i], y=(top + bot) / 2, z=Z_FX)
        b.obj.scale.x = 0.001
        b.show(t0 + starts[i] / V, 0.02)
        clip.sfx(t0 + starts[i] / V, "whoosh")
        b.scale_x(t0 + starts[i] / V, 1.0, FS / V, "linear")
        b.tint(done, GREEN, 0.2)
        l = clip.text("one fsync" if group else "fsync", X0 + starts[i] + FS / 2, (top + bot) / 2, 0.25, BG, "center", "bold", z=Z_FX + 0.2)
        l.show(t0 + starts[i] / V + 0.68, 0.2)
    for i, ly in enumerate(ys):
        done = t0 + (starts[i] + FS) / V
        c = clip.pill("COMMIT ✓", X0 + starts[i] + FS + 0.15, ly, 0.2, GREEN, BG, align="left")
        c.pop(done + 0.05, sfx="confirm")
    return t0 + (max(starts) + FS) / V


T1, T2 = 1.0, 7.1
e1 = panel(1.75, "one fsync for each commit", [0.35, 0.35 + FS, 0.35 + 2 * FS], T1, False)
e2 = panel(-1.7, "group commit", [1.35] * 3, T2, True)
clip.steps([
    (0.6, "three transactions ask to commit at nearly the same time"),
    (2.6, "without grouping, each one waits for an fsync of its own"),
    (4.7, "the third one waits for three fsyncs in a row"),
    (T2 - 0.6, "a flush writes everything in the log buffer, whoever's it is"),
    (T2 + 1.7, "so one fsync makes all three commits durable"),
])
n1 = clip.pill("3 fsyncs", 5.35, 3.02, 0.24, RED, BG)
n2 = clip.pill("1 fsync", 5.35, -0.43, 0.24, GREEN, BG)
n1.pop(e1 + 0.35)
n2.pop(e2 + 0.5)
clip.finish(hold=2.3)
