"""12 · The same inserts with increasing and with random keys: pages end up
about 15/16 full, or split in the middle again and again.

Article: "Keys that arrive in order, and keys that do not" (520 / 723 pages).
"""
from cindex import *

clip = Clip("12_key_order", "keys in order, random keys", number=12)
PW, PH, PITCH, X0 = 1.4, 1.65, 1.68, -6.55
YA, YB = 1.3, -1.75
CAP, NINS = 5, 25                    # five inserts fill a page to 15/16

def simulate():
    """Random inserts; a full page splits. The first seed that ends with 7 pages."""
    for seed in range(1, 2000):
        rnd, pages, ev = random.Random(seed), [0], []
        for _ in range(NINS):
            w = [p + 0.6 for p in pages]
            i = rnd.choices(range(len(pages)), w)[0]
            if pages[i] >= CAP:
                pages[i:i + 1] = [3, 2]
                j = i + 1
                pages[j] += 1
                ev.append((i, True, j))
            else:
                pages[i] += 1
                ev.append((i, False, i))
        if len(pages) == 7 and max(pages) == 5 and min(pages) >= 3:
            return ev, pages
    raise RuntimeError("no seed")

EV, FINAL = simulate()
UNIT = 0.1875                        # one insert

class LeafPage:
    def __init__(self, i, y, t):
        self.y = y
        self.g = clip.box(PW, PH, PANEL, MUTED, 0.03, x=X0 + i * PITCH, y=y, radius=0.07)
        self.fill = clip.rect(PW - 0.14, PH - 0.14, GREEN, y=-PH / 2 + 0.07, z=0.05, parent=self.g, radius=0.0, anchor="bottom", follow=False)
        self.fill.obj.scale.y = 0.001
        self.g.show(t, 0.2); self.fill.fade(t, 0.6, 0.1)
        self.n = 0
    def level(self, t, n, dur=0.14):
        self.n = n
        clip.anim.tween(self.fill.obj, "scale", 1, t, t + dur, max(0.001, n * UNIT), "out")
    def to(self, t, i):
        self.g.move(t, x=X0 + i * PITCH, dur=0.22)
    def flash(self, t):
        o = clip.outline(PW, PH, RED, 0.04, z=0.1, parent=self.g, radius=0.07, follow=False)
        o.fade(t, 1.0, 0.05); o.fade(t + 0.5, 0.0, 0.4)

for y, a, b in ((YA, "increasing keys", "AUTO_INCREMENT"), (YB, "random keys", "a random UUID")):
    clip.text(a, X0 - PW / 2, y + PH / 2 + 0.46, 0.27, WHITE, weight="bold").rise(0.25)
    clip.text(b, X0 - PW / 2 + (len(a) + 1) * clip.ADV * 0.27, y + PH / 2 + 0.46, 0.2, MUTED).rise(0.3)

top, bot = [LeafPage(0, YA, 0.4)], [LeafPage(0, YB, 0.4)]
t0, DT = 1.4, 0.29
dots = 0
def drop(x, y, t):
    d = clip.disc(0.09, RED, x=x, y=y + PH / 2 + 0.14, z=Z_FX)
    d.fade(t - 0.12, 1.0, 0.06); d.move(t - 0.06, y=y, dur=0.16, ease="in"); d.hide(t + 0.1, 0.06)
split_t = []
for k in range(NINS):
    t = t0 + DT * k
    if k // CAP == len(top):
        top.append(LeafPage(len(top), YA, t - 0.12))
    p = top[-1]
    drop(p.g.x, YA, t); p.level(t + 0.05, p.n + 1)
    i, split, j = EV[k]
    q = bot[i]
    if split:
        n = LeafPage(i, YB, t - 0.1)
        bot.insert(i + 1, n)
        for m in range(i + 1, len(bot)):
            bot[m].to(t - 0.08, m)
        q.level(t - 0.08, 3, 0.12); n.level(t - 0.08, 2, 0.12)
        q.flash(t - 0.08); n.flash(t + 0.12)
        clip.sfx(t - 0.05, "whoosh", 0.7)
        split_t.append(t)
        q = bot[j]
        q.level(t + 0.06, q.n + 1)
    else:
        drop(q.g.x, YB, t); q.level(t + 0.05, q.n + 1)
    clip.sfx(t, "tick")
assert [p.n for p in bot] == FINAL
print("splits at", split_t, "final", FINAL)

t = t0 + DT * NINS + 0.1
clip.steps([
    (0.4, "the same rows go into two tables"),
    (2.6, "in order: always the last page, then a new one"),
    (5.2, "random: any page can fill up, and it splits in half"),
    (t, "200,000 rows, loaded both ways"),
    (t + 1.8, "the same rows, 39% more pages"),
])
XR = 7.25
for y, n, mb, col, ti, s in ((YA, "520", "8.1 MB", GREEN, t + 0.2, "about 15/16 full"), (YB, "723", "11.3 MB", RED, t + 0.7, "half to 15/16 full")):
    clip.text(n, XR, y + 0.42, 0.72, col, "right", "heavy").pop(ti)
    clip.text("leaf pages", XR, y - 0.1, 0.24, WHITE, "right", "medium").rise(ti + 0.1)
    clip.text(mb, XR, y - 0.45, 0.24, MUTED, "right", "medium").rise(ti + 0.15)
    clip.text(s, X0 - PW / 2, y - PH / 2 - 0.28, 0.2, MUTED, "left", "medium").rise(ti + 0.3)
clip.pill("+39%", XR, YB - 0.85, 0.26, RED, BG, align="right").pop(t + 1.9, sfx="error")
clip.finish(hold=2.0)
