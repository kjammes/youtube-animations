"""17 · Sorted inserts: where a full page is split.

Article: "The B+ trees underneath" (Splitting a full page; "Both special-case
sorted inserts"). Textbook: half and half. PostgreSQL: the old page is left 90%
full. InnoDB: about 15/16 full: it starts a new page for the new row and moves
nothing (the MySQL article says so).
"""
from animkit import *
from sideview import *

clip = Clip("17_sorted_inserts", "B+ trees · keys that only increase", number=17)
PANELS = [(-4.98, "textbook B+ tree", 0.5, "50%"), (0.0, "PostgreSQL", 0.9, "90%"), (4.98, "InnoDB", 15 / 16, "~15/16")]
PW, PH, BOT, GAP = 1.2, 3.55, -1.65, 1.46

t = 1.3
SPLIT1, SPLIT2 = t + 1.9, t + 5.6
clip.steps([
    (0.5, "keys arrive in order, so every insert goes to the last page"),
    (SPLIT1 - 0.2, "the page is full: the textbook moves half of it to a new page"),
    (SPLIT1 + 1.7, "PostgreSQL and InnoDB leave the old page nearly full"),
    (SPLIT2 - 0.2, "the next page fills up, and the same happens again"),
    (SPLIT2 + 2.0, "smaller keys never come, so the textbook's gaps stay empty"),
])

for n, (cx, name, keep, lab) in enumerate(PANELS):
    t0 = 0.25 + 0.1 * n
    g = clip.box(4.75, 5.85, PANEL, LINE, 0.025, x=cx, y=0.05, z=Z_PANEL - 0.2, radius=0.12)
    g.show(t0)
    clip.text(name, cx - 2.12, 2.6, 0.27, WHITE, weight="bold").rise(t0 + 0.1)
    ps = [Fill(clip, cx + (i - 1) * GAP, BOT, PW, PH, 0.0) for i in range(3)]
    ps[0].g.show(t0 + 0.2)
    ps[0].bar.fade(t, 1.0, 0.05)

    top = keep if name == "InnoDB" else 1.0      # InnoDB never splits the page

    def fill_up(p, t1, dur):
        p.bar.tint(t1, RED, 0.15)
        p.to(t1, top, dur, "linear")

    def split(a, b, t1):
        """a keeps `keep` of its entries, the rest moves to the new page b."""
        b.g.show(t1)
        b.bar.tint(t1, RED, 0.01)
        b.bar.fade(t1 + 0.35, 1.0, 0.05)
        if top > keep:
            a.to(t1 + 0.35, keep, 0.6)
        b.to(t1 + 0.35, 1.0 - keep, 0.6)
        a.bar.tint(t1 + 0.95, MUTED, 0.3)
        l = clip.text(lab, a.cx, BOT - 0.32, 0.27, AMBER if keep < 0.6 else GREEN, "center", "bold")
        l.pop(t1 + 1.1, sfx=None)
        # what stays empty in the old page
        h = (1 - keep) * a.ih
        e = clip.outline(PW - 0.14, max(h, 0.08), AMBER if keep < 0.6 else GREEN, 0.022, x=a.cx, y=BOT + PH - 0.07 - h / 2, z=Z_ROW + 0.1)
        e.fade(t1 + 1.1, 0.8, 0.3)
        return e

    fill_up(ps[0], t + 0.1, 1.5)
    split(ps[0], ps[1], SPLIT1)
    fill_up(ps[1], SPLIT1 + 2.0, 1.5)
    split(ps[1], ps[2], SPLIT2)
    fin = clip.pill("half-full pages" if keep < 0.6 else "nearly full pages", cx, -2.5, 0.2,
                    AMBER if keep < 0.6 else GREEN, BG)
    fin.pop(SPLIT2 + 2.2 + 0.15 * n, sfx="error" if keep < 0.6 else "confirm")
for k in range(5):
    clip.sfx(t + 0.1 + 0.3 * k, "tick")
    clip.sfx(SPLIT1 + 2.0 + 0.3 * k, "tick")
for s in (SPLIT1, SPLIT2):
    clip.sfx(s + 0.35, "whoosh")
clip.finish(hold=2.2)
