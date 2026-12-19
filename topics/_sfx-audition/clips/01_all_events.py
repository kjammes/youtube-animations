"""01 · Plays every event in common/sfx/sfx.json, in file order, with its name,
file(s) and volume on screen, so you can judge the sounds by ear.

   ./build.sh _sfx-audition && ./render.sh preview _sfx-audition

Each event plays twice, 0.6 s apart, so random file choices both get heard.
"""
from animkit import *

clip = Clip("01_all_events", "every sound event", number=1)
events = [k for k in SFX["events"]]
STEP = 1.6
for i, name in enumerate(events):
    ev = SFX["events"][name]
    t = 0.4 + STEP * i
    files = ", ".join(os.path.basename(f) for f in ev["files"])
    g = clip.text(name, 0.0, 0.5, 0.9, RED, "center", "bold")
    g.pop(t, sfx=None)
    d = clip.text("%s   ·   volume %.2f" % (files, ev["volume"]), 0.0, -0.6, 0.2, MUTED, "center")
    d.rise(t + 0.05)
    u = clip.text(ev.get("use", ""), 0.0, -1.1, 0.2, WHITE, "center")
    u.rise(t + 0.1)
    n = clip.text("%d / %d" % (i + 1, len(events)), 0.0, -3.95, 0.2, MUTED, "center")
    n.show(t)
    clip.sfx(t + 0.1, name)
    clip.sfx(t + 0.7, name)
    for it in (g, d, u, n):
        it.fade(t + STEP - 0.25, 0.0, 0.2)
clip.finish(hold=0.3)
