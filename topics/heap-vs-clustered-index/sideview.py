"""
Widgets specific to the heap-vs-clustered-index topic. PostgreSQL is always on
the left and runs first, InnoDB is always on the right.

  views()    HeapView and InnoView stacked in the two halves, under a SQL chip
  Tally      the line under one engine that counts the work an operation cost
  PageBox    a page with slots; Chip: a row or index entry that can move between pages
  Fill       a page drawn as a fill level
"""
from dbviews import *

PGX, INX = L_X0 + 0.02, R_X0 + 0.02            # left edge of each half's content
STACK = dict(layout="stack", size=0.22, row_h=0.33, vgap=0.62, pad=0.12)
TALLY_Y = -3.25


def views(clip, t=0.35, y=1.75, pg=None, inno=None, dx=0.0):
    """Both views, stacked. dx: extra left margin, for pointers drawn down the left side."""
    hv = HeapView(clip, **{**STACK, "y": y, "left": PGX + dx, **(pg or {})})
    iv = InnoView(clip, **{**STACK, "y": y, "left": INX + dx, **(inno or {})})
    hv.show(t)
    iv.show(t + 0.2)
    return hv, iv


def side_pointer(clip, t, src, key, dst, row, color=WHITE, dur=0.5, bulge=0.6):
    """Arrow from an index entry down the left margin to a row of the table below it."""
    a = clip.arrow(src.row_left(key, dx=-0.04), dst.row_left(row, dx=-0.04), (-bulge, 0.0), (-bulge, 0.0), color=color)
    a.draw(t, dur)
    return a


class Tally:
    """items: [(label, start value), ...] in one row; set(t, i, value) flips a number."""

    def __init__(self, clip, x, items, y=TALLY_Y, size=0.34, lsize=0.2, gap=0.55, digits=1):
        self.clip, self.nums, self.labels, self.cards = clip, [], [], []
        for label, v in items:
            nw = digits * clip.ADV * size
            n = clip.text(str(v), x + nw, y, size, WHITE, "right", "bold", z=Z_FX)
            l = clip.text(label, x + nw + 0.14, y, lsize, MUTED, "left", "medium", z=Z_FX)
            self.nums.append(n)
            self.labels.append(l)
            x += nw + 0.14 + clip.text_w(label, lsize) + gap
        self.x1 = x - gap

    def show(self, t):
        for i, (n, l) in enumerate(zip(self.nums, self.labels)):
            n.rise(t + 0.08 * i)
            l.rise(t + 0.08 * i)
        return self

    def set(self, t, i, value, color=RED, settle=None, sfx="swap"):
        self.nums[i] = self.nums[i].swap(t, str(value), color, sfx=sfx, dur=0.3)
        if settle:
            self.nums[i].tint(t + settle, WHITE, 0.4)
        return self

    def verdict(self, t, i, good):
        self.nums[i].tint(t, GREEN if good else RED, 0.3)
        return self


class Chip(Group):
    """A row or an index entry. tail: "row" draws a muted bar for the row's other columns."""

    def __init__(self, clip, w, h, body, x, y, size=0.2, z=Z_ROW, tail=None, align="left", color=WHITE, weight="bold"):
        super().__init__(clip, x, y, z, name=clip._name("chip"))
        self.w, self.h = w, h
        self.bg = clip.rect(w, h, PANEL_HI, parent=self, z=0.0, radius=0.05)
        self.edge = clip.outline(w, h, LINE, 0.022, parent=self, z=0.01, radius=0.05)
        tx = -w / 2 + 0.11 if align == "left" else 0.0
        self.txt = clip.text(body, tx, 0, size, color, align, weight, z=0.03, parent=self)
        self.tail = None
        if tail == "row":
            x0 = -w / 2 + 0.11 + clip.text_w(body, size) + 0.1
            self.tail = clip.bar(w / 2 - 0.1 - x0, h * 0.28, DIM, x=x0, y=0, z=0.02, parent=self)

    def solid(self, t, color=RED, dur=0.2):
        """The row this step is about: filled with a colour, dark text."""
        self.bg.tint(t, color, dur)
        self.edge.tint(t, color, dur)
        self.txt.tint(t, BG, dur)
        if self.tail:
            self.tail.tint(t, BG, dur)
        return self

    def plain(self, t, edge=LINE, color=WHITE, dur=0.35):
        self.bg.tint(t, PANEL_HI, dur)
        self.edge.tint(t, edge, dur)
        self.txt.tint(t, color, dur)
        if self.tail:
            self.tail.tint(t, DIM, dur)
        return self

    def outline(self, t, color, dur=0.25, text=False):
        self.edge.tint(t, color, dur)
        if text:
            self.txt.tint(t, color, dur)
        return self


class PageBox:
    """A page with cap slots, its centre at cx and its top edge at top. The label sits below it."""

    def __init__(self, clip, cx, top, w, cap, ch=0.4, gap=0.08, pad=0.13, label=None, lsize=0.18):
        self.clip, self.cx, self.top, self.w, self.cap, self.ch, self.gap, self.pad = clip, cx, top, w, cap, ch, gap, pad
        self.h = 2 * pad + cap * ch + (cap - 1) * gap
        self.cw = w - 2 * pad
        self.g = clip.box(w, self.h, PANEL, LINE, 0.025, x=cx, y=top - self.h / 2, z=Z_PANEL, radius=0.08, name="Page")
        self.edge = self.g.kids[1]
        self.bottom = top - self.h
        self.label = None
        if label:
            self.label = clip.text(label, 0, -self.h / 2 - 0.22, lsize, MUTED, "center", "medium", z=0.1, parent=self.g)

    def slot(self, i):
        return self.cx, self.top - self.pad - self.ch / 2 - i * (self.ch + self.gap)

    def show(self, t, dur=0.35):
        self.g.show(t, dur)
        return self

    def slide(self, t, cx, dur=0.5):
        self.cx = cx
        self.g.move(t, x=cx, dur=dur, ease="inout")
        return self


def place(chip, page, slot, t, dur=0.5, ease="inout", dy=False):
    """Move a chip into a slot of a page."""
    x, y = page.slot(slot)
    chip.move(t, x=x, y=y, dur=dur, ease=ease)
    return chip


class Fill:
    """A page as a fill level: frac of its height is used."""

    def __init__(self, clip, cx, bottom, w, h, frac=0.0, color=MUTED, label=None):
        self.clip, self.cx, self.bottom, self.w, self.h = clip, cx, bottom, w, h
        self.g = clip.box(w, h, PANEL, LINE, 0.025, x=cx, y=bottom + h / 2, z=Z_PANEL, radius=0.06, name="Page")
        self.ih = h - 0.14
        self.bar = clip.rect(w - 0.14, self.ih, color, x=cx, y=bottom + 0.07, z=Z_ROW, anchor="bottom")
        self.bar.obj.scale.y = max(0.001, frac)
        self.label = clip.text(label or "", cx, bottom - 0.25, 0.2, MUTED, "center", "bold")

    def show(self, t):
        self.g.show(t)
        self.bar.show(t + 0.05)
        if self.label.body:
            self.label.show(t + 0.1)
        return self

    def to(self, t, frac, dur=0.4, ease="inout"):
        self.clip.anim.tween(self.bar.obj, "scale", 1, t, t + dur, max(0.001, frac), ease)
        return self
