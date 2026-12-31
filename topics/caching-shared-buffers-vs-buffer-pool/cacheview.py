"""
cacheview: the page-cache widgets of this topic (from cacheview import *).

  Page        one page tile with its number. Green: a hot page (or a hit), amber dot: dirty, red: moving now
  Clock       PostgreSQL's shared buffers: six frames in a circle, a usage count each, and the clock hand
  FrameRow    the same frames in a row, for the half-frame layouts
  Lru         InnoDB's list: young sublist, midpoint, old sublist (4 + 2 places, as in the article's widget)
  PageRow     a plain row of small pages: the table on disk, the OS page cache

Numbers and orders come from the article's own model (cache-core of its widget).
"""
from animkit import *
from dbviews import engines, PG, INNO, L_X0, L_X1, R_X0, R_X1, L_CX, R_CX

HOT = (1, 2, 3)          # the pages point lookups keep asking for
_z = [0]


class Page(Group):
    """A page tile. Its base colour is green for a hot page, white / grey otherwise."""

    def __init__(self, clip, n, x, y, w=0.95, h=0.58, size=0.3, hot=False, dirty=False, z=None, label=None,
                 quiet=False):
        """quiet: a muted tile, for the copies on disk and in the OS cache."""
        _z[0] += 1
        super().__init__(clip, x, y, (Z_ROW if z is None else z) + 0.01 * (_z[0] % 28), name=clip._name("page %s" % n))
        self.n, self.w, self.h, self.hot = n, w, h, hot
        self.c_frame = LINE if quiet else (GREEN if hot else MUTED)
        self.c_num = GREEN if hot else (MUTED if quiet else WHITE)
        self.fill = clip.rect(w, h, PANEL if quiet else PANEL_HI, parent=self, z=0.0, radius=0.06)
        self.frame = clip.outline(w, h, self.c_frame, 0.03, parent=self, z=0.002, radius=0.06)
        self.num = clip.text(str(n) if label is None else label, 0, 0, size, self.c_num, "center", "bold",
                             parent=self, z=0.004)
        self.dot = clip.disc(0.085, AMBER, x=w / 2 - 0.02, y=h / 2 - 0.02, z=0.006, parent=self, follow=dirty)

    def flash(self, t, color=RED, hold=0.4, dur=0.12, back=0.35):
        """Tint the outline and number; with hold=None it stays that colour."""
        self.frame.tint(t, color, dur)
        self.num.tint(t, color, dur)
        if hold is not None:
            self.settle(t + dur + hold, back)
        return self

    def settle(self, t, dur=0.35):
        self.frame.tint(t, self.c_frame, dur)
        self.num.tint(t, self.c_num, dur)
        return self

    def go(self, t, x, y, dur=0.4, ease="inout"):
        if abs(x - self.x) > 1e-4:
            self.move(t, x=x, dur=dur, ease=ease)
        if abs(y - self.y) > 1e-4:
            self.move(t, y=y, dur=dur, ease=ease)
        return self

    def hop(self, t, x, y, lift=0.9, dur=0.7):
        """Up, across, down: for a page that jumps over others."""
        self.move(t, y=self.y + lift, dur=dur * 0.3, ease="out")
        self.move(t + dur * 0.2, x=x, dur=dur * 0.55, ease="inout")
        self.move(t + dur * 0.7, y=y, dur=dur * 0.3, ease="inout")
        return self

    def evict(self, t, dx=0.0, dy=-0.7, dur=0.4, sfx="vanish"):
        if sfx:
            self.clip.sfx(t, sfx)
        self.frame.tint(t, RED, 0.1)
        self.num.tint(t, RED, 0.1)
        self.move(t + 0.12, x=self.x + dx if dx else None, y=self.y + dy if dy else None, dur=dur, ease="in")
        self.fade(t + 0.12 + dur * 0.35, 0.0, dur * 0.65)
        return self

    def dirty(self, t):
        self.dot.follow = True
        self.dot.pop(t, 0.35, 0.3, sfx=None)
        return self

    def clean(self, t):
        self.dot.fade(t, 0.0, 0.25)
        self.dot.follow = False
        return self


class Frames:
    """Page-sized slots of memory at given points; each holds a tile and shows its usage count."""

    def __init__(self, clip, pts, w=1.25, h=1.05, size=0.3, usage=True, usize=0.19):
        self.clip, self.pts, self.w, self.h, self.size, self.usage, self.usize = clip, pts, w, h, size, usage, usize
        self.tw, self.th = w - 0.2, (h - 0.44 if usage else h - 0.2)
        self.box = [clip.box(w, h, PANEL, LINE, 0.025, x=x, y=y, z=Z_PANEL, radius=0.09, name="frame") for x, y in pts]
        self.page = [None] * len(pts)
        self.u = [None] * len(pts)
        self.lab = [clip.text("free", x, y - (h / 2 - 0.21 if usage else 0), usize, MUTED, "center", "medium", z=Z_PANEL + 0.2)
                    for x, y in pts]
        self.lab_on = [False] * len(pts)

    def slot(self, i):
        x, y = self.pts[i]
        return x, y + (self.h / 2 - 0.1 - self.th / 2 if self.usage else 0)

    def fill(self, i, n, usage=1, hot=False, dirty=False):
        """A page that is there from the start (shown by show())."""
        x, y = self.slot(i)
        self.page[i] = Page(self.clip, n, x, y, self.tw, self.th, self.size, hot, dirty)
        self.u[i] = usage
        self.lab[i].obj.data.body = "usage %d" % usage if self.usage else ""
        self.lab[i].body = self.lab[i].obj.data.body
        return self.page[i]

    def show(self, t, gap=0.05):
        self.clip.sfx(t, "appear")
        for i, b in enumerate(self.box):
            b.show(t + gap * i)
            self.lab[i].show(t + gap * i + 0.1)
            if self.page[i]:
                self.page[i].show(t + gap * i + 0.1)
        return self

    def set_usage(self, t, i, v, color=RED, settle=0.5, sfx=None, dur=0.3):
        self.u[i] = v
        self.lab[i] = self.lab[i].swap(t, "usage %d" % v, color, dur=dur, dy=0.14, sfx=sfx)
        if settle is not None:
            self.lab[i].tint(t + dur + settle, MUTED, 0.4)
        return self

    def hit(self, t, i, sfx="confirm"):
        """A read of a cached page: the count goes up (at most 5), nothing moves."""
        if sfx:
            self.clip.sfx(t, sfx)
        self.page[i].flash(t, GREEN, 0.4)
        self.set_usage(t + 0.05, i, min(5, self.u[i] + 1), GREEN)
        return self

    def tint_box(self, t, i, color, dur=0.2):
        self.box[i].kids[1].tint(t, color, dur)

    def evict(self, t, i, dx=0.0, dy=-0.7, dur=0.4):
        p, self.page[i] = self.page[i], None
        p.evict(t, dx, dy, dur)
        return p

    def put(self, t, i, page, usage=1, dur=0.45, udelay=None, settle=0.5):
        """page (a Page already on screen) flies into frame i."""
        x, y = self.slot(i)
        page.go(t, x, y, dur)
        self.page[i] = page
        self.clip.sfx(t + dur * 0.8, "row")
        if self.usage:
            self.set_usage(t + (dur * 0.7 if udelay is None else udelay), i, usage, RED, settle)
        else:
            self.lab[i].fade(t + dur * 0.4, 0.0, 0.15)
        return page


class Clock(Frames):
    """Frame 0 on top, clockwise. The hand points at the frame it looks at next."""

    def __init__(self, clip, cx, cy, r=2.0, w=1.25, h=1.05, size=0.32, usize=0.2, hand=1.0, start=0):
        pts = [(cx + r * math.cos(math.radians(90 - 60 * k)), cy + r * math.sin(math.radians(90 - 60 * k))) for k in range(6)]
        super().__init__(clip, pts, w, h, size, True, usize)
        self.cx, self.cy, self.r = cx, cy, r
        self.k = start
        self.hand = Group(clip, cx, cy, Z_ARROW, name="clock hand")
        clip.bar(hand - 0.15, 0.07, BLUE, parent=self.hand, z=0.0)
        clip.tri(0.26, BLUE, x=hand, y=0, z=0.01, parent=self.hand)
        clip.disc(0.13, BLUE, parent=self.hand, z=0.02)
        self.hand.obj.rotation_euler[2] = math.radians(90 - 60 * start)

    def show(self, t, gap=0.05, hand=True):
        super().show(t, gap)
        if hand:
            self.hand.show(t + 0.4)
        return self

    def step_to(self, t, k, dur=0.3, sfx="tick"):
        """Turn the hand clockwise to frame k % 6 (k keeps counting up)."""
        while k < self.k:
            k += 6
        self.k = k
        self.hand.rotate(t, 90 - 60 * k, dur, "inout")
        if sfx:
            self.clip.sfx(t + dur * 0.8, sfx)
        return self

    def advance(self, t, dur=0.3, sfx=None):
        return self.step_to(t, self.k + 1, dur, sfx)

    def lower(self, t, settle=0.35):
        """The hand passes the frame it points at: its count drops by one."""
        i = self.k % 6
        self.set_usage(t, i, self.u[i] - 1, RED, settle, sfx=None, dur=0.22)
        return self


class FrameRow(Frames):
    def __init__(self, clip, x, y, n=6, w=1.05, h=0.95, gap=0.14, size=0.27, usage=True, usize=0.17):
        """(x, y): left edge, centre height."""
        super().__init__(clip, [(x + w / 2 + i * (w + gap), y) for i in range(n)], w, h, size, usage, usize)
        self.x0, self.x1 = x, x + n * w + (n - 1) * gap


class Lru:
    """The LRU list, head on the left. Places 0-3 are the young sublist, 4-5 the old one.
    split=False: one plain list."""

    def __init__(self, clip, x, y, w=1.0, h=0.62, gap=0.12, mid=0.45, size=0.28, split=True, lsize=0.19, empty=True,
                 ends=True, young="young sublist", old="old sublist", pad=0.14):
        self.clip, self.x0, self.y, self.w, self.h, self.gap, self.size = clip, x, y, w, h, gap, size
        self.mid = mid if split else 0.0
        self.split = split
        self.chips = {}
        self.order = [None] * 6
        P = pad
        self.x1 = self.slot(5)[0] + w / 2
        a0, a1 = self.slot(0)[0] - w / 2 - P, self.slot(3 if split else 5)[0] + w / 2 + P
        self.parts, self.labels = [], []
        H = h + 2 * P
        self.H = H
        spans = [(a0, a1, young if split else "")]
        if split:
            spans.append((self.slot(4)[0] - w / 2 - P, self.slot(5)[0] + w / 2 + P, old))
        self.spans = spans
        for b0, b1, lab in spans:
            g = clip.box(b1 - b0, H, PANEL, LINE, 0.025, x=(b0 + b1) / 2, y=y, z=Z_PANEL, radius=0.1, name="sublist")
            self.parts.append(g)
            self.labels.append(clip.text(lab, b0 + 0.04, y + H / 2 + 0.22, lsize, WHITE, weight="bold"))
        self.empties = [clip.outline(w, h, LINE, 0.02, x=self.slot(i)[0], y=y, z=Z_PANEL + 0.1, radius=0.06)
                        for i in range(6)] if empty else []
        self.ends = []
        if ends:
            self.ends = [clip.text("head", a0 + 0.04, y - H / 2 - 0.2, lsize * 0.95, MUTED),
                         clip.text("tail", spans[-1][1] - 0.04, y - H / 2 - 0.2, lsize * 0.95, MUTED, "right")]
        self.mid_x = (spans[0][1] + spans[-1][0]) / 2 if split else None

    def slot(self, i):
        return self.x0 + self.w / 2 + i * (self.w + self.gap) + (self.mid if i >= 4 else 0.0), self.y

    def fill(self, young, old=(), hot=(), dirty=()):
        for i, n in self._pairs(young, old):
            x, y = self.slot(i)
            self.chips[n] = Page(self.clip, n, x, y, self.w, self.h, self.size, n in hot, n in dirty)
            self.order[i] = n
        return self

    @staticmethod
    def _pairs(young, old):
        return [(i, n) for i, n in enumerate(young)] + [(4 + i, n) for i, n in enumerate(old)]

    def show(self, t, gap=0.05):
        self.clip.sfx(t, "appear")
        for s in self.parts + self.labels + self.ends + self.empties:
            s.show(t)
        for i, n in enumerate(self.order):
            if n is not None:
                self.chips[n].show(t + 0.1 + gap * i)
        return self

    def arrange(self, t, young, old=(), dur=0.35, skip=()):
        """Slide every page to its place in the new order (pages in skip are moved by the caller)."""
        self.order = [None] * 6
        for i, n in self._pairs(young, old):
            self.order[i] = n
            if n not in skip:
                self.chips[n].go(t, *self.slot(i), dur=dur)
        return self

    def evict(self, t, n, dx=0.75, dy=0.0, dur=0.35, sfx="vanish"):
        p = self.chips.pop(n)
        p.evict(t, dx, dy, dur, sfx)
        return p

    def insert(self, t, page, i, dur=0.45, sfx="row"):
        """page (already on screen) flies to place i; call arrange first to open the gap."""
        self.chips[page.n] = page
        self.order[i] = page.n
        page.go(t, *self.slot(i), dur=dur)
        if sfx:
            self.clip.sfx(t + dur * 0.8, sfx)
        return page

    def to_head(self, t, n, young, old=(), lift=0.95, dur=0.8):
        """A read page hops to the head; the others shift to make room."""
        p = self.chips[n]
        self.clip.sfx(t, "whoosh")
        self.arrange(t + dur * 0.25, young, old, dur=dur * 0.5, skip=(n,))
        p.hop(t, *self.slot(0), lift=lift, dur=dur)
        return p


class PageRow:
    """Small numbered pages in a row (or in rows of cols): a file on disk, the OS page cache."""

    def __init__(self, clip, x, y, pages=range(1, 13), w=0.62, h=0.48, gap=0.1, size=0.22, title=None, note=None, hot=HOT,
                 cols=None, vgap=0.12, tsize=0.2, slots=None):
        self.clip, self.w, self.h, self.size, self.x0, self.y = clip, w, h, size, x, y
        self.gap = gap
        self.cols = cols or 99
        self.vgap = vgap
        self.hot = hot
        self.tiles = {}
        pages = list(pages)
        n_places = min(self.cols, slots or len(pages))
        self.x1 = x + n_places * (w + gap) - gap
        for i, n in enumerate(pages):
            self.tiles[n] = Page(clip, n, *self.place(i), w=w, h=h, size=size, hot=n in hot, z=Z_PANEL + 0.1, quiet=True)
        self.order = pages
        self.texts = []
        self.outl = [clip.outline(w, h, LINE, 0.02, x=self.place(i)[0], y=self.place(i)[1], z=Z_PANEL, radius=0.06)
                     for i in range(slots or 0)]
        if title:
            self.texts.append(clip.text(title, x + 0.02, y + h / 2 + 0.24, tsize, WHITE, weight="bold"))
            if note:
                self.texts.append(clip.text(note, x + 0.02 + (len(title) + 1.5) * clip.ADV * tsize, y + h / 2 + 0.24,
                                            tsize * 0.92, MUTED))

    def place(self, i):
        r, c = divmod(i, self.cols)
        return self.x0 + self.w / 2 + c * (self.w + self.gap), self.y - r * (self.h + self.vgap)

    def pos(self, n):
        return self.place(self.order.index(n))

    def show(self, t, gap=0.03):
        self.clip.sfx(t, "appear")
        for s in self.texts + self.outl:
            s.show(t)
        for i, n in enumerate(self.order):
            self.tiles[n].show(t + gap * i)
        return self

    def copy(self, t, n, w, h, size, color=RED, hot=None, z=Z_FX - 0.4):
        """A second tile of page n on top of its place here, ready to fly to a cache."""
        x, y = self.pos(n)
        p = Page(self.clip, n, x, y, w, h, size, hot=(n in self.hot) if hot is None else hot, z=z)
        p.set_scale_now(self.w / w)
        p.fade(t, 1.0, 0.08)
        p.scale(t + 0.05, 1.0, 0.35)
        if color:
            p.flash(t, color, hold=None, dur=0.01)
        return p


def tag(clip, t, body, x, y, color=WHITE, size=0.2, align="left", weight="medium", sfx=None):
    s = clip.text(body, x, y, size, color, align, weight, z=Z_FX)
    s.rise(t, dy=0.1, dur=0.3, sfx=sfx)
    return s
