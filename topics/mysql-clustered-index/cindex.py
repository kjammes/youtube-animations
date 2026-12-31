"""
cindex: widgets for the mysql-clustered-index clips (from cindex import *).
The accounts table as PRIMARY leaf / idx_owner / undo log comes from
common/dbviews.py (InnoView); this module adds the pieces around it:

  cell()        one small labelled box with a highlight
  row_chip()    a complete row (id, owner, balance) that can move between pages
  ClusterTree   internal page with 3 and 5 over three linked leaf pages of rows
  RecRow        the records of one page in key order: inf 1 2 ... 10 sup
  inno()        InnoView at the size that fills the frame
  small_index() a secondary index other than idx_owner
  sql()         clip.sql with the mysql> prompt
"""
from animkit import *
from dbviews import *

ROWS6 = [(1, "atom eve", 100), (2, "invincible", 200), (3, "omni-man", 300), (4, "rex splode", 400),
         (5, "cecil", 500), (6, "robot", 600)]


def sql(clip, t, body, **kw):
    return clip.sql(t, body, prompt="mysql>", **kw)


def cell(clip, body, x, y, w, h, size=0.24, fill=PANEL_HI, stroke=MUTED, ink=WHITE, z=Z_TEXT, weight="bold"):
    g = clip.box(w, h, fill, stroke, 0.025, x=x, y=y, z=z, radius=min(0.07, h / 4))
    g.stroke = g.kids[1]
    g.hl = clip.rect(w - 0.05, h - 0.05, RED, z=0.05, parent=g, radius=min(0.06, h / 5), follow=False)
    g.txt = clip.text(body, 0, 0, size, ink, "center", weight, z=0.1, parent=g)
    return g


def lit(g, t, color=RED, a=0.09, dur=0.2, ink=None):
    """Highlight a cell: outline, fill and (optionally) text."""
    g.hl.tint(t, color, 0.01)
    g.hl.fade(t, a, dur)
    g.stroke.tint(t, color, dur)
    if ink:
        g.txt.tint(t, ink, dur)
    return g


def unlit(g, t, dur=0.35, stroke=MUTED, ink=None):
    g.hl.fade(t, 0.0, dur)
    g.stroke.tint(t, stroke, dur)
    if ink:
        g.txt.tint(t, ink, dur)
    return g


def row_chip(clip, row, x, y, w, size=0.23, h=0.42):
    """A whole row. Group centred on (x, y); .hl is its highlight."""
    g = Group(clip, x, y, Z_TEXT, name=clip._name("row %d" % row[0]))
    g.back = clip.rect(w, h, PANEL_HI, z=0.0, parent=g, radius=0.06)
    g.hl = clip.rect(w, h, RED, z=0.02, parent=g, radius=0.06, follow=False)
    clip.text(str(row[0]), -w / 2 + 0.2, 0, size, WHITE, "left", "bold", z=0.1, parent=g)
    clip.text(row[1], -w / 2 + 0.65, 0, size, WHITE, "left", "medium", z=0.1, parent=g)
    clip.text(str(row[2]), w / 2 - 0.2, 0, size, WHITE, "right", "medium", z=0.1, parent=g)
    return g


def chip_flash(g, t, color=RED, a=0.09, hold=0.9):
    g.hl.tint(t, color, 0.01)
    g.hl.fade(t, a, 0.2)
    if hold is not None:
        g.hl.fade(t + 0.2 + hold, 0.0, 0.4)


class ClusterTree:
    W, GAP, RH = 4.1, 0.95, 0.5

    def __init__(self, clip, y_root, y_leaf):
        self.clip, self.y_root, self.y_leaf = clip, y_root, y_leaf
        self.xs = [-(self.W + self.GAP), 0.0, self.W + self.GAP]
        self.H = 2 * self.RH + 0.26
        self.root = clip.box(2.9, 0.68, PANEL, MUTED, 0.03, x=0, y=y_root, radius=0.1)
        self.keys = [cell(clip, str(k), x, y_root, 0.62, 0.46, 0.26) for k, x in ((3, -0.5), (5, 0.5))]
        self.root_label = clip.text("internal page", -1.62, y_root, 0.2, MUTED, "right", "medium")
        self.leaves, self.labels, self.arrows = [], [], []
        for i, x in enumerate(self.xs):
            self.leaves.append(clip.box(self.W, self.H, PANEL, LINE, 0.03, x=x, y=y_leaf, radius=0.1))
            self.labels.append(clip.text("leaf page", x - self.W / 2 + 0.02, y_leaf + self.H / 2 + 0.22, 0.2, MUTED, "left", "medium"))
            p0 = ((-1.0, 0.0, 1.0)[i], y_root - 0.34)
            p1 = (x, y_leaf + self.H / 2 + 0.03)
            self.arrows.append(clip.arrow(p0, p1, (0, -0.55), (0, 0.55), color=MUTED, width=0.03, head=0.13))

    def slot(self, i):
        """Centre of the slot of row i (0-based, in key order)."""
        return self.xs[i // 2], self.y_leaf + self.RH * (0.5 - i % 2)

    def show_root(self, t):
        self.root.show(t)
        self.root_label.show(t + 0.1)
        for k, g in enumerate(self.keys):
            g.pop(t + 0.15 + 0.1 * k)

    def show_leaves(self, t):
        for i in range(3):
            self.arrows[i].draw(t + 0.12 * i, 0.4)
            self.leaves[i].show(t + 0.2 + 0.12 * i)
            self.labels[i].show(t + 0.25 + 0.12 * i)

    def link(self, t):
        """The two links between neighbouring leaves."""
        out = []
        for i in (0, 1):
            x0, x1 = self.xs[i] + self.W / 2, self.xs[i + 1] - self.W / 2
            for s in (1, -1):
                a, b = (x0 + 0.08, x1 - 0.08) if s > 0 else (x1 - 0.08, x0 + 0.08)
                y = self.y_leaf + 0.17 * s
                ar = self.clip.arrow((a, y), (b, y), color=BLUE, width=0.035, head=0.14)
                ar.draw(t + 0.25 * i + (0.0 if s > 0 else 0.12), 0.35)
                out.append(ar)
        return out


class RecRow:
    """Records in key order with their next links: inf, 1 ... 10, sup."""
    W, GAP, H = 0.92, 0.24, 0.72

    def __init__(self, clip, y, n=10):
        self.clip, self.y = clip, y
        names = ["inf"] + list(range(1, n + 1)) + ["sup"]
        pitch = self.W + self.GAP
        self.x = {k: (i - (len(names) - 1) / 2) * pitch for i, k in enumerate(names)}
        self.names, self.cells, self.next = names, {}, {}
        for k in names:
            self.cells[k] = cell(clip, str(k), self.x[k], y, self.W, self.H, 0.28 if isinstance(k, int) else 0.21,
                                 ink=WHITE if isinstance(k, int) else MUTED)
        for a, b in zip(names, names[1:]):
            self.next[a] = clip.arrow((self.x[a] + self.W / 2 + 0.01, y), (self.x[b] - self.W / 2 - 0.01, y), color=MUTED,
                                      width=0.03, head=0.12)

    def show(self, t, gap=0.05):
        for i, k in enumerate(self.names):
            self.cells[k].pop(t + gap * i, 0.35)
            if k in self.next:
                self.next[k].draw(t + gap * i + 0.25, 0.15, sfx=None)

    def top(self, k, dx=0.0, dy=0.05):
        return self.x[k] + dx, self.y + self.H / 2 + dy

    def bottom(self, k, dx=0.0, dy=0.05):
        return self.x[k] + dx, self.y - self.H / 2 - dy

    def span(self, a, b):
        return self.x[a] - self.W / 2, self.x[b] + self.W / 2


INNO_KW = dict(size=0.32, row_h=0.46, pad=0.19, gap=0.7, left=-6.9, y=2.0, vgap=0.95, primary_note="the table, in id order")


def inno(clip, **kw):
    """InnoView sized so that idx_owner, PRIMARY and the undo log fill the frame (below a SQL chip)."""
    return InnoView(clip, **dict(INNO_KW, **kw))


def small_index(clip, name, col, x, y, rows, capacity, size=0.32, row_h=0.46, wch=12, pad=0.19):
    """A second secondary index, same columns as idx_owner: value, id, state."""
    T = Table(clip, x, y, [(col, wch, "left"), ("id", 2, "right"), ("state", 7, "left")], capacity=capacity, title=name,
              note="on " + col, name=name, size=size, row_h=row_h, pad=pad)
    for v, i in rows:
        T.add((v, i), [v, i, "live"], colors=[None, None, GREEN])
    return T
