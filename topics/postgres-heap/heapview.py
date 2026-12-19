"""
Widgets specific to the postgres-heap topic: the article's running example
(two indexes + heap page 0) and the free space map bar. Generic pieces live in
common/animkit.py.
"""
from animkit import *


def fsm_bar(clip, x, y, frac, label="page 0", note=None, width=4.6):
    """Free space map: a title and one bar of free space for a page.
    Returns (group, fill); fill.scale_x(t, f) changes the free fraction."""
    g = Group(clip, x, y, Z_PANEL, name=clip._name("FSM"))
    clip.text("free space map", 0.02, 0.0, 0.25, WHITE, weight="bold", parent=g)
    clip.text(note or "approx. free space per page", 0.02 + 15 * clip.ADV * 0.25, 0.0, 0.2, MUTED, parent=g)
    clip.text(label, 0.02, -0.58, 0.22, WHITE, weight="medium", parent=g)
    bx = 0.02 + (len(label) + 1.5) * clip.ADV * 0.22
    clip.rect(width, 0.28, PANEL_HI, x=bx, y=-0.58, z=0.0, parent=g, anchor="left", radius=0.05)
    fill = clip.rect(width, 0.28, GREEN, x=bx, y=-0.58, z=0.05, parent=g, anchor="left", radius=0.05)
    fill.obj.scale.x = frac
    clip.text("free", bx + width + 0.18, -0.58, 0.2, GREEN, weight="medium", parent=g)
    return g, fill


# ---------------------------------------------------------------------------
# HeapView: the article's running example. Two indexes on the left, heap
# page 0 on the right, the starting rows from "A table to follow along with".
# ---------------------------------------------------------------------------
START_ROWS = [
    # lp, xmin, xmax, t_ctid, id, owner, balance, state
    (1, 750, 0, "(0,1)", 1, "atom eve", 100, "live"),
    (2, 750, 0, "(0,2)", 2, "invincible", 200, "live"),
    (3, 750, 0, "(0,3)", 3, "omni-man", 300, "live"),
]
STATE_COLORS = {"live": GREEN, "old": AMBER, "dead": AMBER, "redirect": BLUE, "unused": DIM, "aborted": AMBER}
HEAP_COLS = [("lp", 2, "right"), ("xmin", 4, "right"), ("xmax", 4, "right"), ("t_ctid", 6, "left"),
             ("id", 2, "right"), ("owner", 12, "left"), ("balance", 7, "right"), ("state", 8, "left")]


class HeapView:
    def __init__(self, clip, rows=START_ROWS, y=2.15, owner_idx=True, capacity=4, idx_capacity=4,
                 left=-7.05, gap=1.0, heap_note="tuples in no order", index_rows=None):
        self.clip = clip
        iw = 12
        self.pkey = Table(clip, left, y, [("id", iw, "left"), ("TID", 5, "left")], capacity=idx_capacity,
                          title="accounts_pkey", note="index on id", name="pkey")
        hx = left + self.pkey.W + gap
        self.heap = Table(clip, hx, y, HEAP_COLS, capacity=capacity, title="heap page 0", note=heap_note, name="heap")
        self.oidx = None
        if owner_idx:
            oy = y - self.pkey.H - 0.95
            self.oidx = Table(clip, left, oy, [("owner", iw, "left"), ("TID", 5, "left")], capacity=idx_capacity,
                              title="accounts_owner_idx", note="on owner", name="owner_idx")
        for r in rows:
            self.add_heap(r)
        if index_rows is None:
            for r in rows:
                if r[7] in ("live", "old"):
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
        return self.heap.add(r[0], list(r), t=t, slot=slot, colors=colors, flash=flash)

    def show(self, t):
        self.heap.show(t)
        self.pkey.show(t + 0.12)
        if self.oidx:
            self.oidx.show(t + 0.24)
        return self

    def set_state(self, t, lp, state, settle=None):
        return self.heap.set(t, lp, "state", state, STATE_COLORS.get(state, WHITE), settle)

    def pointer(self, t, table, key, lp, color=MUTED, dur=0.45):
        """Arrow from an index entry to its heap row, drawn at t."""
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
