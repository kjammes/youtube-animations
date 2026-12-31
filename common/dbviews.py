"""
dbviews: the accounts table as PostgreSQL and InnoDB store it. Shared by every
database topic (from dbviews import *); generic pieces live in animkit.py.

  HeapView   accounts_pkey, accounts_owner_idx and heap page 0 (PostgreSQL)
  InnoView   idx_owner, the PRIMARY leaf page and the undo log (MySQL / InnoDB)
  engines()  the two engine headings with a divider, for side-by-side clips

Both views take layout="wide" (indexes on the left, the table on the right:
one engine fills the frame) or layout="stack" (indexes on top, the table below:
one engine fits in half of the frame; use size=0.2, row_h=0.3, vgap=0.6, pad=0.12).
"""
from animkit import *

# ---------------------------------------------------------------------------
# Side by side
# ---------------------------------------------------------------------------
PG, INNO = "PostgreSQL", "MySQL (InnoDB)"
L_X0, L_X1, R_X0, R_X1 = -7.4, -0.2, 0.2, 7.4      # the two halves of the frame
L_CX, R_CX = (L_X0 + L_X1) / 2, (R_X0 + R_X1) / 2


def engines(clip, t=0.2, y=3.35, left=PG, right=INNO, sub_left=None, sub_right=None, size=0.3, bottom=-3.4,
            t_right=None):
    """Headings for the two halves and the line between them. y: 3.35 without a
    SQL chip, 2.45 below one. Returns (left heading, right heading, divider)."""
    out = []
    for x, name, sub, ti in ((L_X0, left, sub_left, t), (R_X0, right, sub_right, t + 0.1 if t_right is None else t_right)):
        h = clip.text(name, x + 0.02, y, size, WHITE, weight="bold")
        h.rise(ti)
        if sub:
            s = clip.text(sub, x + 0.02 + (len(name) + 1) * clip.ADV * size, y, 0.19, MUTED)
            s.rise(ti + 0.08)
        out.append(h)
    d = clip.line((0.0, y + 0.2), (0.0, bottom), LINE, 0.02)
    d.draw(t, 0.6)
    return out[0], out[1], d


# ---------------------------------------------------------------------------
# PostgreSQL
# ---------------------------------------------------------------------------
START_ROWS = [
    # lp, xmin, xmax, t_ctid, id, owner, balance, state
    (1, 750, 0, "(0,1)", 1, "atom eve", 100, "live"),
    (2, 750, 0, "(0,2)", 2, "invincible", 200, "live"),
    (3, 750, 0, "(0,3)", 3, "omni-man", 300, "live"),
]
STATE_COLORS = {"live": GREEN, "old": AMBER, "dead": AMBER, "redirect": BLUE, "unused": DIM, "aborted": AMBER,
                "deleted": AMBER}
HEAP_COLS = [("lp", 2, "right"), ("xmin", 4, "right"), ("xmax", 4, "right"), ("t_ctid", 6, "left"),
             ("id", 2, "right"), ("owner", 12, "left"), ("balance", 7, "right"), ("state", 8, "left")]
HEAP_FIELDS = [c[0] for c in HEAP_COLS]


def pick_cols(cols, names):
    return [c for c in cols if c[0] in names] if names else cols


class HeapView:
    """Rows are always given in full (see START_ROWS), whatever cols shows."""

    def __init__(self, clip, rows=START_ROWS, y=2.15, owner_idx=True, capacity=4, idx_capacity=4,
                 left=-7.05, gap=1.0, heap_note="tuples in no order", index_rows=None,
                 layout="wide", size=0.26, row_h=0.46, cols=None, vgap=0.95, pad=0.17, pkey=True):
        self.clip = clip
        kw = dict(size=size, row_h=row_h, pad=pad)
        iw = 12
        self.names = [c[0] for c in pick_cols(HEAP_COLS, cols)]
        self.pkey = self.oidx = None
        stack = layout == "stack"
        if pkey:
            self.pkey = Table(clip, left, y, [("id", iw if not stack else 8, "left"), ("TID", 5, "left")],
                              capacity=idx_capacity, title="accounts_pkey", note=None if stack else "index on id",
                              name="pkey", **kw)
        if owner_idx:
            if stack:
                ox, oy = left + (self.pkey.W + 0.45 if pkey else 0.0), y
            else:
                ox, oy = left, y - ((self.pkey.H + vgap) if pkey else 0.0)
            self.oidx = Table(clip, ox, oy, [("owner", iw, "left"), ("TID", 5, "left")], capacity=idx_capacity,
                              title="accounts_owner_idx", note=None if stack else "on owner", name="owner_idx", **kw)
        first = self.pkey or self.oidx
        if stack:
            hx, hy = left, y - (first.H + vgap if first else 0.0)
        else:
            hx, hy = left + (first.W + gap if first else 0.0), y
        self.heap = Table(clip, hx, hy, pick_cols(HEAP_COLS, cols), capacity=capacity, title="heap page 0",
                          note=heap_note, name="heap", **kw)
        for r in rows:
            self.add_heap(r)
        if index_rows is None:
            for r in rows:
                if r[7] in ("live", "old") and self.pkey:
                    self.pkey.add(("id", r[4], r[0]), [r[4], "(0,%d)" % r[0]])
            if self.oidx:
                for r in sorted([r for r in rows if r[7] in ("live", "old")], key=lambda r: r[5]):
                    self.oidx.add(("owner", r[5], r[0]), [r[5], "(0,%d)" % r[0]])
        else:
            for k, v in index_rows.get("pkey", []):
                self.pkey.add(k, v)
            for k, v in index_rows.get("owner", []):
                self.oidx.add(k, v)

    def add_heap(self, r, t=None, slot=None, flash=True):
        colors = [None] * 7 + [STATE_COLORS.get(r[7], WHITE)]
        if r[7] in ("dead", "old"):
            colors = [MUTED] * 7 + [STATE_COLORS[r[7]]]
        if r[7] in ("unused",):
            colors = [DIM] * 8
        keep = [HEAP_FIELDS.index(n) for n in self.names]
        return self.heap.add(r[0], [r[i] for i in keep], t=t, slot=slot, colors=[colors[i] for i in keep], flash=flash)

    def show(self, t):
        self.heap.show(t)
        if self.pkey:
            self.pkey.show(t + 0.12)
        if self.oidx:
            self.oidx.show(t + 0.24)
        return self

    def set_state(self, t, lp, state, settle=None):
        return self.heap.set(t, lp, "state", state, STATE_COLORS.get(state, WHITE), settle)

    def pointer(self, t, table, key, lp, color=MUTED, dur=0.45):
        """Arrow from an index entry to its heap row, drawn at t (wide layout)."""
        p0 = table.row_right(key, dx=0.04)
        p1 = self.heap.row_left(lp, dx=-0.04)
        a = self.clip.arrow(p0, p1, (0.5, 0.0), (-0.5, 0.0), color=color)
        a.draw(t, dur)
        return a

    def slot_note(self, t, table, body, slot=None, color=GREEN, size=0.2):
        """A short note written in an empty row of a table (default: the last slot)."""
        s = table.capacity - 1 if slot is None else slot
        return self.clip.note(t, body, table.x0 + table.pad, table.y0 + table.slot_y(s), size, color)

    def chain(self, t, lp_from, lp_to, color=RED, dur=0.55, bulge=0.75):
        """t_ctid link drawn down the right edge of the heap table."""
        p0 = self.heap.row_right(lp_from, dx=0.06)
        p1 = self.heap.row_right(lp_to, dx=0.06)
        a = self.clip.arrow(p0, p1, (bulge, 0.0), (bulge, 0.0), color=color)
        a.draw(t, dur)
        return a


# ---------------------------------------------------------------------------
# MySQL / InnoDB. Labels are those of the site's widget: undo records are U1,
# U2, ... and a row's roll_ptr shows the record it points at ("-" for none).
# ---------------------------------------------------------------------------
INNO_ROWS = [
    # id, trx_id, roll_ptr, owner, balance, state
    (1, 750, "-", "atom eve", 100, "live"),
    (2, 750, "-", "invincible", 200, "live"),
    (3, 750, "-", "omni-man", 300, "live"),
]
INNO_COLS = [("id", 2, "right"), ("trx_id", 6, "right"), ("roll_ptr", 8, "left"), ("owner", 12, "left"),
             ("balance", 7, "right"), ("state", 7, "left")]
INNO_FIELDS = [c[0] for c in INNO_COLS]
UNDO_COLS = [("record", 6, "left"), ("row", 4, "left"), ("old value", 16, "left"), ("old trx_id", 10, "right"),
             ("old roll_ptr", 12, "left")]
UNDO_FIELDS = [c[0] for c in UNDO_COLS]


class InnoView:
    """Keys: rows by id in .primary, (owner, id) in .sec, "U1" in .undo."""

    def __init__(self, clip, rows=INNO_ROWS, y=2.15, sec=True, undo=True, capacity=4, sec_capacity=4, undo_capacity=2,
                 left=-7.05, gap=1.0, layout="wide", size=0.26, row_h=0.46, cols=None, undo_cols=None, vgap=0.95,
                 pad=0.17, primary_note="clustered index leaf: the table, in id order", sec_note="on owner",
                 sec_rows=None, undo_rows=()):
        self.clip = clip
        kw = dict(size=size, row_h=row_h, pad=pad)
        self.names = [c[0] for c in pick_cols(INNO_COLS, cols)]
        self.undo_names = [c[0] for c in pick_cols(UNDO_COLS, undo_cols)]
        self.sec = self.undo = None
        if sec:
            self.sec = Table(clip, left, y, [("owner", 12, "left"), ("id", 2, "right"), ("state", 7, "left")],
                             capacity=sec_capacity, title="idx_owner", note=sec_note, name="idx_owner", **kw)
        if layout == "stack":
            px, py = left, y - (self.sec.H + vgap if sec else 0.0)
        else:
            px, py = left + (self.sec.W + gap if sec else 0.0), y
        self.primary = Table(clip, px, py, pick_cols(INNO_COLS, cols), capacity=capacity, title="PRIMARY",
                             note=primary_note, name="PRIMARY", **kw)
        if undo:
            self.undo = Table(clip, px, py - self.primary.H - vgap, pick_cols(UNDO_COLS, undo_cols),
                              capacity=undo_capacity, title="undo log", note="old versions", name="undo", **kw)
        for r in rows:
            self.add_row(r)
        if self.sec:
            if sec_rows is None:
                sec_rows = [(r[3], r[0], r[5]) for r in sorted(rows, key=lambda r: (r[3], r[0]))]
            for s in sec_rows:
                self.add_sec(s)
        for u in undo_rows:
            self.add_undo(u)

    @staticmethod
    def _colors(state, n):
        c = MUTED if state == "deleted" else None
        return [c] * (n - 1) + [STATE_COLORS.get(state, WHITE)]

    def add_row(self, r, t=None, slot=None, flash=True):
        """r = (id, trx_id, roll_ptr, owner, balance, state); with t it slides in at its place in key order."""
        if slot is None:
            slot = sum(1 for k in self.primary.order if k < r[0])
        colors = self._colors(r[5], 6)
        keep = [INNO_FIELDS.index(n) for n in self.names]
        return self.primary.add(r[0], [r[i] for i in keep], t=t, slot=slot, colors=[colors[i] for i in keep], flash=flash)

    def add_sec(self, s, t=None, slot=None, flash=True):
        """s = (owner, id[, state]); sorted by owner, then id."""
        owner, i, state = (tuple(s) + ("live",))[:3]
        if slot is None:
            slot = sum(1 for k in self.sec.order if k < (owner, i))
        return self.sec.add((owner, i), [owner, i, state], t=t, slot=slot, colors=self._colors(state, 3), flash=flash)

    def add_undo(self, u, t=None, flash=True):
        """u = (record, row, old value, old trx_id, old roll_ptr), e.g. ("U1", "id 2", "balance 200", 750, "-")."""
        keep = [UNDO_FIELDS.index(n) for n in self.undo_names]
        colors = [BLUE, None, AMBER, None, None]
        return self.undo.add(u[0], [u[i] for i in keep], t=t, colors=[colors[i] for i in keep], flash=flash)

    def show(self, t):
        self.primary.show(t)
        if self.sec:
            self.sec.show(t + 0.12)
        if self.undo:
            self.undo.show(t + 0.24)
        return self

    def delete_mark(self, t, table, key):
        """Set the delete mark: the state flips to 'deleted', the rest goes grey. It keeps its place."""
        r = table.rows[key]
        for c in r["cells"][:-1]:
            c.tint(t + 0.2, MUTED, 0.4)
        return table.set(t, key, "state", "deleted", AMBER)

    def pointer(self, t, key, row_id, color=BLUE, dur=0.45):
        """Arrow from an idx_owner entry to its PRIMARY row (wide layout)."""
        a = self.clip.arrow(self.sec.row_right(key, dx=0.04), self.primary.row_left(row_id, dx=-0.04), (0.5, 0.0),
                            (-0.5, 0.0), color=color)
        a.draw(t, dur)
        return a

    def roll(self, t, row_id, record, color=BLUE, dur=0.55, bulge=0.9):
        """The roll pointer: from the right edge of a row down to its undo record."""
        a = self.clip.arrow(self.primary.row_right(row_id, dx=0.06), self.undo.row_right(record, dx=0.06),
                            (bulge, 0.0), (bulge, 0.0), color=color)
        a.draw(t, dur)
        return a
