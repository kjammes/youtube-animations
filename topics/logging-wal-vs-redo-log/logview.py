"""
logview: widgets shared by the WAL / redo log clips.

  LogStrip   the log as a track that grows to the right along the LSN, with a flushed and a checkpoint mark
  Page       a page as a Table with its page LSN and a dirty / clean pill
  regions()  the two halves "in memory" and "on disk"
  fly()      a copy travelling from one place to another
  crash()    the power failing over one area

Colours in this topic: a log record or page that exists only in memory is RED, on disk GREEN, no longer needed
DIM. LSNs and the checkpoint mark are BLUE (they point into the log). An out-of-date copy on disk is AMBER.
"""
from animkit import *

# Pages of the accounts table, as the article's widget has them
HEAP_COLS = [("lp", 2, "right"), ("xmin", 4, "right"), ("xmax", 4, "right"), ("id", 2, "right"),
             ("owner", 11, "left"), ("balance", 7, "right")]
PRIM_COLS = [("id", 2, "right"), ("trx_id", 6, "right"), ("owner", 11, "left"), ("balance", 7, "right")]
ROW_COLS = [("id", 3, "right"), ("owner", 12, "left"), ("balance", 8, "right")]
UNDO_COLS = [("entry", 6, "left"), ("txn", 4, "right"), ("kind", 9, "left"), ("row", 5, "left"), ("old values", 22, "left")]
ROWS = [(1, [1, "atom eve", 100]), (2, [2, "invincible", 200]), (3, [3, "omni-man", 300])]
HEAP_ROWS = [(1, [1, 750, 0, 1, "atom eve", 100]), (2, [2, 750, 0, 2, "invincible", 200]),
             (3, [3, 750, 0, 3, "omni-man", 300])]
PRIM_ROWS = [(1, [1, 750, "atom eve", 100]), (2, [2, 750, "invincible", 200]), (3, [3, 750, "omni-man", 300])]


class Mark(Group):
    """A vertical mark on a LogStrip with a label above (up) or below it."""

    def __init__(self, clip, x, y, label, color, up=True, length=1.0, size=0.2):
        super().__init__(clip, x, y, Z_ARROW, name=clip._name("mark"))
        s = 1 if up else -1
        clip.rect(0.045, length, color, x=0, y=0.06 * s, parent=self, z=0.0)
        self.label = clip.text(label, 0, s * (length / 2 + 0.24), size, color, "center", "bold", parent=self, z=0.01)

    def say(self, t, label, color):
        self.label = self.label.swap(t, label, color)
        return self


class LogStrip:
    """Records are drawn wide enough for their label, not to scale. A record's LSN is the position where it ends,
    as in the article's widget. Keys are the LSNs."""

    def __init__(self, clip, x, y, w, title=None, h=0.62, start=1000, size=0.2, lsn_size=0.18, stub=0.5, gap=0.05,
                 numbers=True, title_dy=0.95, axis=True):
        self.clip, self.x, self.y, self.w, self.h = clip, x, y, w, h
        self.size, self.lsn_size, self.gap, self.numbers = size, lsn_size, gap, numbers
        self.track = clip.box(w, h + 0.16, PANEL, LINE, 0.025, x=x + w / 2, y=y, radius=0.08)
        self.old = clip.rect(stub - 0.12, h, LINE, x=x + 0.07 + (stub - 0.12) / 2, y=y, z=Z_ROW, radius=0.05)
        self.title = clip.text(title, x + 0.02, y + title_dy, 0.24, WHITE, weight="bold") if title else None
        self.axis = clip.text("LSN →", x + w - 0.02, y + title_dy, 0.18, MUTED, "right") if axis else None
        self.cur = x + stub
        self.start = start
        self.pos = {start: self.cur}
        self.recs = {}
        self.start_txt = self._num(start) if numbers else None
        self.flushed = self.ckpt = None
        self.flushed_lsn = start

    def _num(self, lsn):
        return self.clip.text(str(lsn), self.pos[lsn], self.y - self.h / 2 - 0.27, self.lsn_size, BLUE, "center", "medium")

    def show(self, t):
        self.clip.sfx(t, "appear")
        self.track.show(t)
        self.old.show(t + 0.1)
        for i in (self.title, self.axis, self.start_txt):
            if i:
                i.show(t + 0.1)
        for r in self.recs.values():
            if r["t"] is None:
                r["g"].show(t + 0.2)
                r["hl"].fade(t + 0.2, 0.05)
                if r["num"]:
                    r["num"].show(t + 0.2)
        return self

    def add(self, lsn, label, w=None, t=None, color=RED, sub=None):
        """Append a record that ends at lsn. With t it drops onto the end of the log at t."""
        clip = self.clip
        if w is None:
            w = max(clip.text_w(label, self.size), clip.text_w(sub or "", 0.17)) + 0.36
        x = self.cur + w / 2
        g = Group(clip, x, self.y, Z_ROW, name=clip._name("record %s" % lsn))
        clip.rect(w - self.gap, self.h, PANEL_HI, parent=g, z=0.0, radius=0.06)
        edge = clip.outline(w - self.gap, self.h, color, 0.03, parent=g, z=0.02, radius=0.06)
        hl = clip.rect(w - self.gap, self.h, color, parent=g, z=0.01, radius=0.06, follow=False)
        txt = clip.text(label, 0, 0.11 if sub else 0, self.size, WHITE, "center", "medium", parent=g, z=0.1) if label else None
        s2 = clip.text(sub, 0, -0.15, 0.17, MUTED, "center", parent=g, z=0.1) if sub else None
        self.cur += w
        self.pos[lsn] = self.cur
        num = self._num(lsn) if self.numbers else None
        r = self.recs[lsn] = {"g": g, "edge": edge, "hl": hl, "txt": txt, "sub": s2, "num": num, "x": x, "w": w, "t": t}
        if t is not None:
            clip.sfx(t, "row")
            g.rise(t, dy=-0.4, dur=0.4)
            hl.fade(t, 0.05, 0.3)
            if num:
                num.show(t + 0.25)
        return r

    def right(self, lsn):
        return self.pos[lsn]

    def rec_bottom(self, lsn, dy=-0.08):
        return (self.recs[lsn]["x"], self.y - self.h / 2 + dy)

    # marks ----------------------------------------------------------------------
    def flush_mark(self, t, lsn=None, word="flushed", size=0.2):
        lsn = self.start if lsn is None else lsn
        self.word, self.flushed_lsn = word, lsn
        self.flushed = Mark(self.clip, self.pos[lsn], self.y, self._lab(word, lsn), GREEN, True, self.h + 0.3, size)
        self.flushed.show(t)
        return self.flushed

    def ckpt_mark(self, t, lsn=None, word="checkpoint", size=0.2):
        """Its label sits below the LSN number of the record it stands at."""
        lsn = self.start if lsn is None else lsn
        if self.numbers:
            self.ckpt = Mark(self.clip, self.pos[lsn], self.y, word, BLUE, True, self.h + 0.3, size)
            self.ckpt.label.obj.location.y = -self.h / 2 - 0.62 - self.clip.CAP * size / 2
        else:
            self.ckpt = Mark(self.clip, self.pos[lsn], self.y - 0.16, word, BLUE, False, self.h + 0.6, size)
        self.ckpt.show(t)
        return self.ckpt

    def _lab(self, word, lsn):
        return "%s %s" % (word, lsn) if self.numbers else word

    def flush(self, t, lsn, dur=0.6, sfx="whoosh"):
        """The flushed mark sweeps to lsn; the records it passes are on disk."""
        x0, x1 = self.pos[self.flushed_lsn], self.pos[lsn]
        if sfx:
            self.clip.sfx(t, sfx)
        if self.flushed:
            self.flushed.move(t, x=x1, dur=dur, ease="linear")
            if self.numbers:
                self.flushed.say(t + dur * 0.4, self._lab(self.word, lsn), GREEN)
        for k, r in self.recs.items():
            if x0 < self.pos[k] <= x1 + 1e-6:
                self.paint(t + dur * (self.pos[k] - x0) / max(1e-6, x1 - x0) - 0.1, k, GREEN)
        self.flushed_lsn = lsn
        return t + dur

    def checkpoint(self, t, lsn, dur=0.6, dim=True):
        self.clip.sfx(t, "whoosh")
        self.ckpt.move(t, x=self.pos[lsn], dur=dur, ease="inout")
        if dim:
            for k, r in self.recs.items():
                if self.pos[k] <= self.pos[lsn] + 1e-6 and not r.get("dim"):
                    self.dim(t + dur * 0.6, k)

    def paint(self, t, lsn, color, dur=0.3, a=0.05):
        r = self.recs[lsn]
        r["edge"].tint(t, color, dur)
        r["hl"].tint(t, color, dur)
        if self.clip.anim.value(r["hl"].obj, "color", 3) != a:
            r["hl"].fade(t, a, dur)

    def dim(self, t, lsn, dur=0.4):
        r = self.recs[lsn]
        r["dim"] = True
        self.paint(t, lsn, DIM, dur, 0.0)
        if r["txt"]:
            r["txt"].tint(t, DIM, dur)

    def lose(self, t, lsn):
        """The record never left memory: it drops out."""
        r = self.recs[lsn]
        r["g"].move_by(t, dy=-0.35, dur=0.5, ease="in")
        r["g"].fade(t, 0.0, 0.5)
        r["hl"].fade(t, 0.0, 0.4)
        if r["num"]:
            r["num"].fade(t, 0.0, 0.3)


class Page(Table):
    """A page: a Table with the page LSN at the right end of its title line and a state pill next to it."""

    def __init__(self, clip, x, y, cols, rows, lsn=None, title="data page", where=None, capacity=None, size=0.24,
                 row_h=0.4, pad=0.15, width=None):
        if width:                       # stretch the columns to a total width
            pad = (width - sum(c[1] for c in cols) * clip.ADV * size) / (2 * len(cols))
        super().__init__(clip, x, y, cols, capacity=capacity or len(rows), size=size, row_h=row_h, title=title,
                         note=where, pad=pad, name="page")
        for k, v in rows:
            self.add(k, v)
        self.lsn = clip.text("LSN %s" % lsn, self.W - 0.02, 0.33, size, BLUE, "right", "bold", parent=self.g, z=0.2) if lsn else None
        self.pill = None
        self.edge = self.panel.kids[1]

    @property
    def cx(self):
        return self.x0 + self.W / 2

    @property
    def cy(self):
        return self.y0 - self.H / 2

    def show(self, t, dur=0.4):
        super().show(t, dur)
        if self.lsn:
            self.lsn.show(t + 0.12, dur)
        return self

    def set_lsn(self, t, lsn):
        self.lsn = self.lsn.swap(t, "LSN %s" % lsn, BLUE)
        return self

    def lsn_xy(self):
        return (self.x0 + self.W - 0.02 - self.clip.text_w(self.lsn.body, self.size) / 2, self.y0 + 0.33)

    def state(self, t, word, color, sfx="pop"):
        if self.pill:
            self.pill.hide(t, 0.15)
        x = self.W - (self.clip.text_w("LSN 1000", self.size) + 0.17 if self.lsn else 0)
        self.pill = self.clip.pill(word, x, 0.33, 0.18, color, BG, parent=self.g, z=0.3, align="right", pad=0.12)
        self.pill.pop(t + 0.1, sfx=sfx)
        self.edge.tint(t + 0.1, color, 0.3)
        return self

    def dirty(self, t, sfx="pop"):
        return self.state(t, "dirty", RED, sfx)

    def clean(self, t, sfx="pop"):
        return self.state(t, "clean", GREEN, sfx)

    def lose(self, t, keep_panel=True):
        """Memory is gone: everything on the page vanishes."""
        for i, k in enumerate(list(self.order)):
            for c in self.rows[k]["cells"]:
                c.fade(t + 0.04 * i, 0.0, 0.3)
            if self.clip.anim.value(self.rows[k]["hl"].obj, "color", 3) > 0:
                self.rows[k]["hl"].fade(t, 0.0, 0.2)
        if self.pill:
            self.pill.hide(t, 0.2)
        if self.lsn:
            self.lsn.hide(t, 0.3)
        self.edge.tint(t + 0.45, DIM, 0.3)
        if self.title:
            self.title.tint(t, DIM, 0.3)
        return self


def regions(clip, t, y0=2.3, y1=-3.4, left="in memory", right="on disk", gap=0.4):
    """Two outlined halves with a label in the top left corner of each."""
    out = []
    w = 7.4 - gap / 2
    for i, (cx, lab) in enumerate(((-gap / 2 - w / 2, left), (gap / 2 + w / 2, right))):
        g = clip.box(w, y0 - y1, None, LINE, 0.025, x=cx, y=(y0 + y1) / 2, z=Z_BG + 0.5, radius=0.14)
        clip.text(lab, -w / 2 + 0.28, (y0 - y1) / 2 - 0.32, 0.22, MUTED, "left", "bold", z=0.1, parent=g)
        g.show(t + 0.1 * i)
        g.cx = cx
        out.append(g)
    return out


def fly(clip, t, p0, p1, w, h, color=WHITE, dur=0.6, sfx="whoosh", scale=1.0):
    """A translucent copy (w x h) travels from p0 to p1 and dissolves on arrival."""
    g = Group(clip, p0[0], p0[1], Z_FX, name=clip._name("copy"))
    f = clip.rect(w, h, color, parent=g, z=0.0, radius=0.08)
    o = clip.outline(w, h, color, 0.035, parent=g, z=0.01, radius=0.08)
    if sfx:
        clip.sfx(t, sfx)
    f.fade(t, 0.035, 0.12)
    o.fade(t, 1.0, 0.12)
    g.move(t + 0.05, x=p1[0], y=p1[1], dur=dur, ease="inout")
    if scale != 1.0:
        g.scale(t + 0.05, scale, dur, "inout")
    f.fade(t + dur + 0.05, 0.0, 0.25)
    o.fade(t + dur + 0.05, 0.0, 0.25)
    return t + dur + 0.05


BOLT = [(0.12, 0.62), (-0.32, -0.08), (-0.03, -0.08), (-0.14, -0.62), (0.32, 0.13), (0.03, 0.13)]


def crash(clip, t, x, y, w, h, label="power fails", hold=1.2, stay=False, size=0.24, scale=1.0, at=None):
    """A red flash over (w x h) at (x, y), a bolt and a label (at `at`, default the middle). What happens to the
    things below it is up to the clip."""
    fl = clip.rect(w, h, RED, x=x, y=y, z=Z_COVER, radius=0.14)
    fl.fade(t, 0.12, 0.06).fade(t + 0.08, 0.03, 0.12).fade(t + 0.22, 0.09, 0.05).fade(t + 0.3, 0.0, 0.5)
    g = Group(clip, *(at or (x, y)), Z_COVER + 0.1, name=clip._name("bolt"))
    clip._mesh(clip._name("bolt"), [(px * scale, py * scale) for px, py in BOLT], [tuple(range(6))], RED, 0,
                   0.2 if label else 0, 0, g, 0.0, True)
    if label:
        g.kids.append(clip.pill(label, 0, -0.72 * scale, size, RED, BG, parent=g, z=0.1))
    g.pop(t, 0.35, sfx="error")
    if not stay:
        g.fade(t + hold, 0.0, 0.3)
    return g


def card(clip, x, y, title, where, lsn, w=5.2, h=0.85):
    """A page as one line: name, where the copy is, its LSN. (x, y) is the left end."""
    g = clip.box(w, h, PANEL, LINE, 0.025, x=x + w / 2, y=y, radius=0.1)
    clip.text(title, -w / 2 + 0.22, 0, 0.23, WHITE, weight="bold", parent=g, z=0.1)
    clip.text(where, -w / 2 + 0.22 + (len(title) + 1) * clip.ADV * 0.23, 0, 0.2, MUTED, parent=g, z=0.1)
    g.lsn = clip.text("LSN %s" % lsn, w / 2 - 0.22, 0, 0.23, BLUE, "right", "bold", parent=g, z=0.1)
    g.edge = g.kids[1]
    return g
