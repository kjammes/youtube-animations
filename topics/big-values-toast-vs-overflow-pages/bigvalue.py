"""
bigvalue: widgets for the big values clips (from bigvalue import *).

  Block      a value drawn as a bar: resize() (compress, grow), move(), tint()
  Card       one page as a small box, empty or holding part of a value:
               slots=4       a toast page with up to four chunks
               fill=0..1     an overflow page, filled from the top
  Chain      a row of overflow pages with next-page arrows
  Engines2   row 2 and its big value in both engines, side by side
  rows_in    many rows packed in a page, as two meshes (row, notes)
  counter    a label with a number that can be changed
  acct_table the accounts table with the notes column, as a page of rows

Colours: a live value is GREEN, an old value AMBER, a pointer BLUE, whatever is
being read, written or refused right now RED. The other columns are grey.
"""
from animkit import *
from dbviews import engines, PG, INNO, L_X0, L_X1, R_X0, R_X1, L_CX, R_CX, STATE_COLORS

FILLS = {GREEN: "#1f4a3a", AMBER: "#4d3a1c", RED: "#4f1a26", BLUE: "#1d3a52", LINE: PANEL, DIM: PANEL,
         MUTED: "#333333", WHITE: "#3a3a3a"}

# The model's numbers (the article's widget, big-value-core.js)
CHUNK_ID = 41007
SIZES = ("200 B", "5 kB", "200 kB")


class Block:
    """A bar with an outline that keeps its line width when it is resized.
    (x, y) is the middle of its left edge."""

    def __init__(self, clip, x, y, w, h, color=GREEN, label=None, size=0.22, ink=WHITE, z=Z_ROW, lw=0.03):
        self.clip, self.lw, self.w, self.h = clip, lw, w, h
        self.g = Group(clip, x, y, z, name=clip._name("block"))
        self.f = clip.rect(1, 1, FILLS[color], z=0.0, parent=self.g, anchor="left")
        self.e = [clip.bar(1, lw, color, z=0.02, parent=self.g), clip.bar(1, lw, color, z=0.02, parent=self.g),
                  clip.rect(lw, 1, color, z=0.02, parent=self.g), clip.rect(lw, 1, color, z=0.02, parent=self.g)]
        self._place(w, h)
        self.label = clip.text(label, w / 2, 0, size, ink, "center", "bold", z=0.1, parent=self.g) if label else None
        self.color = color

    def _geo(self, w, h):
        l = self.lw
        return [(self.f, 0, 0, w, h), (self.e[0], 0, h / 2 - l / 2, w, 1), (self.e[1], 0, -h / 2 + l / 2, w, 1),
                (self.e[2], l / 2, 0, 1, h), (self.e[3], w - l / 2, 0, 1, h)]

    def _place(self, w, h):
        for s, x, y, sx, sy in self._geo(w, h):
            s.obj.location.x, s.obj.location.y = x, y
            s.obj.scale = (sx, sy, 1)

    @property
    def x(self):
        return self.g.x

    @property
    def y(self):
        return self.g.y

    def show(self, t, dur=0.3):
        self.g.fade(t, 1.0, dur)
        return self

    def hide(self, t, dur=0.3):
        self.g.fade(t, 0.0, dur)
        return self

    def fade(self, t, a, dur=0.3):
        self.g.fade(t, a, dur)
        return self

    def move(self, t, x=None, y=None, dur=0.5, ease="inout"):
        self.g.move(t, x, y, dur, ease)
        return self

    def resize(self, t, w=None, h=None, dur=0.6, ease="inout"):
        w = self.w if w is None else w
        h = self.h if h is None else h
        for s, x, y, sx, sy in self._geo(w, h):
            s.move(t, x, y, dur, ease)
            s.scale(t, sx, dur, ease, sy=sy)
        if self.label:
            self.label.move(t, x=w / 2, dur=dur, ease=ease)
        self.w, self.h = w, h
        return self

    def tint(self, t, color, dur=0.3):
        self.f.tint(t, FILLS[color], dur)
        for e in self.e:
            e.tint(t, color, dur)
        self.color = color
        return self

    def relabel(self, t, body, color=WHITE):
        self.label = self.label.swap(t, body, color)
        return self


class Card:
    """One page, centred on (x, y). label sits above it."""

    def __init__(self, clip, x, y, w, h, label=None, slots=0, used=0, last=1.0, fill=None, color=GREEN, size=0.18,
                 inside=None, z=Z_PANEL, visible=True):
        self.clip, self.x, self.y, self.w, self.h = clip, x, y, w, h
        self.f = clip.rect(w, h, PANEL, x=x, y=y, z=z, radius=0.05)
        self.o = clip.outline(w, h, LINE, 0.028, x=x, y=y, z=z + 0.02, radius=0.05)
        self.parts, self.slots, self.slot_h = [], slots, 0
        pad = 0.07
        if slots:
            self.slot_h = (h - 2 * pad) / slots
            for i in range(used):
                k = last if i == used - 1 else 1.0
                sx, sy = self.slot_xy(i)
                self.parts.append(clip.rect((w - 2 * pad) * k, self.slot_h - 0.05, color, x=sx, y=sy, z=z + 0.03,
                                            anchor="left", radius=0.02))
        if fill:
            self.parts.append(clip.rect(w - 2 * pad, (h - 2 * pad) * fill, color, x=x, y=y + h / 2 - pad, z=z + 0.03,
                                        anchor="top", radius=0.03))
        self.base_color = color
        self.part_a = 0.62 if (slots or fill) else 1.0
        self.label = clip.text(label, x, y + h / 2 + 0.2, size, MUTED, "center", "medium") if label else None
        self.inside = clip.text(inside, x, y, size, WHITE, "center", "bold", z=z + 0.1) if inside else None

    def slot_xy(self, i):
        """Left-middle of slot i (0 = top)."""
        return self.x - self.w / 2 + 0.07, self.y + self.h / 2 - 0.07 - self.slot_h * (i + 0.5)

    def show(self, t, dur=0.3, parts=True):
        self.f.fade(t, 1.0, dur)
        self.o.fade(t, 1.0, dur)
        for s in (self.label, self.inside):
            if s:
                s.fade(t, 1.0, dur)
        if parts:
            self.show_parts(t, dur)
        return self

    def show_parts(self, t, dur=0.3):
        for p in self.parts:
            p.fade(t, self.part_a, dur)
        return self

    def hide(self, t, dur=0.3, a=0.0):
        for s in [self.f, self.o, self.label, self.inside] + self.parts:
            if s:
                s.fade(t, a, dur)
        return self

    def empty(self, t, dur=0.35):
        """The page is free for reuse: its contents go, the box goes dim."""
        for p in self.parts:
            p.fade(t, 0.0, dur)
        self.o.tint(t, LINE, dur)
        return self

    def edge(self, t, color, dur=0.2):
        self.o.tint(t, color, dur)
        return self

    def paint(self, t, color, dur=0.3, edge=None):
        """Colour of the contents (and of the outline, if given)."""
        for p in self.parts:
            p.tint(t, color, dur)
        if edge:
            self.o.tint(t, edge, dur)
        return self

    def read(self, t, settle=0.35, sfx="tick", after=WHITE):
        """The page is read: a red flash, then a white outline."""
        if sfx:
            self.clip.sfx(t, sfx)
        self.o.tint(t, RED, 0.08)
        self.f.tint(t, FILLS[RED], 0.08)
        self.o.tint(t + settle, after, 0.3)
        self.f.tint(t + settle, PANEL_HI, 0.3)
        return self

    def reset(self, t, dur=0.3):
        self.o.tint(t, LINE, dur)
        self.f.tint(t, PANEL, dur)
        return self


class Chain:
    """n overflow pages in a row, x = left end; the last one is filled to `last`. With
    rtl=True page 1 is at the right end (under a pointer that comes down that side)."""

    def __init__(self, clip, x, y, n, w=0.84, h=0.95, gap=0.24, last=0.5, color=GREEN, size=0.18, rtl=False):
        self.clip = clip
        self.cards, self.links = [], []
        for i in range(n):
            c = n - 1 - i if rtl else i
            self.cards.append(Card(clip, x + w / 2 + c * (w + gap), y, w, h, fill=last if i == n - 1 else 1.0, color=color,
                                   inside=str(i + 1), size=size))
        d = -1 if rtl else 1
        for a, b in zip(self.cards, self.cards[1:]):
            self.links.append(clip.arrow((a.x + d * (w / 2 + 0.02), y), (b.x - d * (w / 2 + 0.02), y), color=BLUE, width=0.03,
                                         head=min(0.12, gap * 0.55)))

    def show(self, t, gap=0.05, dur=0.25, links=True):
        for i, c in enumerate(self.cards):
            c.show(t + gap * i, dur)
            if links and i:
                self.links[i - 1].draw(t + gap * i, 0.15, sfx=None)
        return self

    def hide(self, t, dur=0.3):
        for c in self.cards:
            c.hide(t, dur)
        for l in self.links:
            l.fade(t, 0.0, dur)
        return self

    def paint(self, t, color, gap=0.0):
        for i, c in enumerate(self.cards):
            c.paint(t + gap * i, color)
        return self


def rows_in(clip, x, y, w, h, n, cols=1, notes=0.6, notes_color=GREEN, gap=0.3, max_h=None, z=Z_ROW):
    """n rows packed column by column in a w x h page area (centre x, y): one mesh for
    the small columns, one for the notes part (share `notes` of each row)."""
    per = -(-n // cols)
    cw, rh = w / cols, h / per
    bh = rh * (1 - gap)
    v = ([], [])
    f = ([], [])
    for i in range(n):
        c, r = divmod(i, per)
        x0 = -w / 2 + c * cw + 0.03
        x1 = x0 + cw - 0.06
        xm = x1 - (x1 - x0) * notes
        yc = h / 2 - rh * (r + 0.5)
        for k, (a, b) in enumerate(((x0, xm), (xm, x1))):
            j = len(v[k])
            v[k].extend([(a, yc - bh / 2), (b, yc - bh / 2), (b, yc + bh / 2), (a, yc + bh / 2)])
            f[k].append((j, j + 1, j + 2, j + 3))
    a = clip._mesh(clip._name("rows"), v[0], f[0], MUTED, x, y, z, None, 0.0, True)
    b = clip._mesh(clip._name("notes"), v[1], f[1], notes_color, x, y, z, None, 0.0, True)
    return a, b


class counter:
    """A small label with a big number after it; to(t, value) changes the number."""

    def __init__(self, clip, x, y, label, value="0", size=0.24, num=0.36, color=WHITE):
        self.l = clip.text(label, x, y, size, MUTED, "left", "medium")
        self.n = clip.text(value, x + clip.text_w(label + " ", size) + 0.08, y, num, color, "left", "heavy")

    def show(self, t):
        self.l.rise(t)
        self.n.fade(t + 0.05, 1.0, 0.3)
        return self

    def to(self, t, value, color=WHITE, sfx="swap", dur=0.3):
        self.n = self.n.swap(t, str(value), color, dur=dur, sfx=sfx)
        return self

    def hide(self, t, dur=0.3):
        self.l.fade(t, 0.0, dur)
        self.n.fade(t, 0.0, dur)
        return self


ACCT = [(1, "atom eve", 100, "140 B, in line"), (2, "invincible", 200, ""), (3, "omni-man", 300, "90 B, in line")]


def acct_table(clip, x, y, title, note, row2, size=0.24, row_h=0.42, rows=(1, 2, 3), capacity=3, notes_w=16, color2=BLUE,
               state=False, pad=0.16):
    """accounts with the notes column. row2 is what the notes cell of id 2 says."""
    cols = [("id", 2, "right"), ("owner", 10, "left"), ("balance", 7, "right"), ("notes", notes_w, "left")]
    if state:
        cols.append(("state", 5, "left"))
    tb = Table(clip, x, y, cols, capacity=capacity, size=size, row_h=row_h, title=title, note=note, pad=pad)
    for r in ACCT:
        if r[0] in rows:
            v = list(r) + (["live"] if state else [])
            c = [None] * 3 + [color2 if r[0] == 2 else MUTED] + ([GREEN] if state else [])
            if r[0] == 2:
                v[3] = row2
            tb.add(r[0], v, colors=c)
    return tb


class Engines2:
    """Row 2 in both engines, one half of the frame each, for the update and cleanup clips.
    PostgreSQL: .heap and .toast[n] (n-th value: nine pages of chunks). InnoDB: .prim,
    .undo and .chain[n] (n-th value: 13 pages)."""

    TW, CHW, SY, SH = 0.6, 0.4, (-1.5, -2.62), 0.62

    def __init__(self, clip, t=0.15, values=1, undo_cap=1, heap_rows=None, undo_rows=(), notes=("→ chunk 41007", "→ chain 1")):
        self.clip = clip
        kw = dict(size=0.24, row_h=0.38, pad=0.15)
        engines(clip, t, y=2.45, bottom=-3.4)
        self.heap = Table(clip, L_X0, 1.65, [("lp", 2, "right"), ("id", 2, "right"), ("owner", 10, "left"), ("balance", 7, "right"),
                                            ("notes", 13, "left"), ("state", 5, "left")], capacity=2, title="heap page 0", **kw)
        for r in heap_rows or [(1, 200, notes[0], "live")]:
            self.heap.add(r[0], self.tup(*r), colors=self.tup_colors(r[3]))
        self.prim = Table(clip, R_X0, 1.65, [("id", 2, "right"), ("owner", 10, "left"), ("balance", 7, "right"),
                                            ("notes", 13, "left"), ("state", 5, "left")], capacity=1, title="PRIMARY",
                          note="leaf page", **kw)
        self.prim.add(2, [2, "invincible", 200, notes[1], "live"], colors=[None] * 3 + [BLUE, GREEN])
        self.undo = Table(clip, R_X0, 0.2, [("record", 6, "left"), ("row", 4, "left"), ("old value", 22, "left")], capacity=undo_cap,
                          title="undo log", **kw)
        for u in undo_rows:
            self.undo.add(u[0], u, colors=[BLUE, None, AMBER])
        self.toast, self.chain, self.tl, self.cl = [], [], [], []
        for n in range(values):
            y = self.SY[n]
            self.toast.append([Card(clip, L_X0 + self.TW / 2 + i * (self.TW + 0.13), y, self.TW, self.SH, slots=4,
                                    used=4 if i < 8 else 2, last=0.4 if i == 8 else 1.0) for i in range(9)])
            self.chain.append(Chain(clip, R_X0, y, 13, self.CHW, self.SH, 0.13, last=0.5, size=0.17, rtl=True))
            self.tl.append(clip.text("chunk_id %d: 34 chunks in 9 toast pages" % (CHUNK_ID + n), L_X0 + 0.02, y + 0.52, 0.22, MUTED))
            self.cl.append(clip.text("chain %d: 13 overflow pages" % (n + 1), R_X0 + 0.02, y + 0.52, 0.22, MUTED))

    @staticmethod
    def tup(lp, bal, notes, state):
        return [lp, 2, "invincible", bal, notes, state]

    @staticmethod
    def tup_colors(state):
        old = state != "live"
        return [MUTED if old else None] * 4 + [MUTED if old else BLUE, STATE_COLORS[state]]

    def show(self, t=0.2, values=(0,), undo=True):
        self.heap.show(t)
        self.prim.show(t + 0.1)
        self.undo.show(t + 0.2)
        for n in values:
            self.show_toast(t + 0.25, n, 0.02)
            self.show_chain(t + 0.35, n, 0.02)
        return self

    def show_toast(self, t, n, gap=0.08, sfx=None):
        self.tl[n].show(t)
        for i, c in enumerate(self.toast[n]):
            c.show(t + gap * i, 0.2)
            if sfx:
                self.clip.sfx(t + gap * i, sfx)

    def show_chain(self, t, n, gap=0.06, sfx=None):
        self.cl[n].show(t)
        self.chain[n].show(t, gap, 0.2)
        if sfx:
            for i in range(13):
                self.clip.sfx(t + gap * i, sfx)

    def paint_toast(self, t, n, color):
        for c in self.toast[n]:
            c.paint(t, color)

    def tuple_old(self, t, lp, state="old"):
        for i in range(5):
            self.heap.rows[lp]["cells"][i].tint(t, MUTED, 0.3)
        self.heap.set(t, lp, "state", state, AMBER)

    def to_toast(self, t, lp, n, bulge=0.7, dy=0.0, color=BLUE, top=False):
        """Pointer from a heap tuple to the toast pages of value n, into the right edge or the top."""
        c = self.toast[n][-1]
        p0 = self.heap.row_right(lp, dx=0.05)
        if top:
            a = self.clip.arrow(p0, (c.x, c.y + c.h / 2 + 0.04), (0.6, 0.0), (0.0, 0.9), color=color, width=0.045, head=0.16)
        else:
            a = self.clip.arrow(p0, (c.x + c.w / 2 + 0.05, c.y + dy), (bulge, 0.0), (bulge, 0.0), color=color, width=0.045,
                                head=0.16)
        a.draw(t, 0.5)
        return a

    def to_chain(self, t, n, color=BLUE, undo=None):
        """Pointer from the PRIMARY row (or an undo record) to page 1 of value n."""
        c = self.chain[n].cards[0]
        p0 = self.undo.row_right(undo, dx=0.05) if undo else self.prim.row_right(2, dx=0.05)
        if n == 0:
            h0, h1, p1 = (1.4, 0.0), (0.0, 0.5 if undo else 1.0), (c.x, c.y + c.h / 2 + 0.04)
        else:
            h0, h1, p1 = (1.95, 0.0), (0.3, 0.6), (c.x + c.w / 2 + 0.05, c.y)
        a = self.clip.arrow(p0, p1, h0, h1, color=color, width=0.045, head=0.16)
        a.draw(t, 0.5)
        return a
