"""
lockview: widgets of the locking topic (from lockview import *).

  Lane / Strip   a session's statements, typed in, with a waiting state. Lanes stand side by side
                 (A left, B right) when one engine is on screen; full-width strips (A above B) when
                 both engines are, because left / right then means the engine.
  LockTag        "padlock  A  X, record lock": one lock, held (GREEN) or waiting (AMBER)
  LockList       a table of lock entries whose last column is the state
  IndexLine      index records 1, 2, 3, 6 with the gaps between them, and locks drawn on both

Colours of this topic, in every clip: held / granted = GREEN, waiting = AMBER, error = RED.
Sessions A and B have no colour, only a letter. Old row versions are grey (not amber).
"""
from animkit import *
from dbviews import *

HELD, WAIT, ERR = GREEN, AMBER, RED
TRX = {"A": 751, "B": 752}
KEYWORDS = {"SELECT", "FROM", "WHERE", "UPDATE", "SET", "INSERT", "INTO", "VALUES", "BETWEEN", "AND", "FOR", "COMMIT",
            "BEGIN", "ROLLBACK", "NOWAIT", "SKIP", "LOCKED", "LIMIT", "ORDER", "BY"}
UPD_A = "UPDATE accounts SET balance = balance - 50 WHERE id = 2"
UPD_B = "UPDATE accounts SET balance = balance + 30 WHERE id = 2"
SEL = "SELECT balance FROM accounts WHERE id = 2"
RANGE = "SELECT * FROM accounts WHERE id BETWEEN 2 AND 5 FOR UPDATE"
INS4 = "INSERT INTO accounts VALUES (4, 'rex splode', 400)"


# ---------------------------------------------------------------------------
# Small pieces
# ---------------------------------------------------------------------------
def pulse(item, t0, t1, low=0.3, period=0.6):
    """Fade an item down and up while something waits (ends fully visible at t1 or just before)."""
    t = t0
    while t + period <= t1 + 1e-6:
        item.fade(t, low, period / 2, "sine")
        item.fade(t + period / 2, 1.0, period / 2, "sine")
        t += period
    return item


def padlock(clip, x, y, s=0.26, color=HELD, z=Z_FX, parent=None):
    """A padlock about s wide, centred on (x, y). .unlock(t) lifts the shackle and fades it out."""
    g = Group(clip, x, y, z, parent, name=clip._name("padlock"))
    if parent is not None:
        parent.kids.append(g)
    clip.rect(s, 0.72 * s, color, y=-0.2 * s, z=0.0, parent=g, radius=0.13 * s)
    R, r, leg = 0.36 * s, 0.22 * s, 0.2 * s
    arc = [math.radians(a) for a in range(0, 181, 10)]
    outer = [(R, -leg)] + [(R * math.cos(a), R * math.sin(a)) for a in arc] + [(-R, -leg)]
    inner = [(r, -leg)] + [(r * math.cos(a), r * math.sin(a)) for a in arc] + [(-r, -leg)]
    n = len(outer)
    faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    g.shackle = clip._mesh(clip._name("shackle"), outer + inner, faces, color, 0.0, 0.3 * s, 0.01, g, 0.0, True)

    def unlock(t, dur=0.35):
        g.shackle.move_by(t, dy=0.2 * s, dur=0.18)
        g.fade(t + 0.15, 0.0, dur)
        return g
    g.unlock = unlock
    return g


def badge(clip, who, x, y, r=0.2, z=Z_FX, parent=None):
    """The round letter of a session (no colour: colours are for lock states)."""
    g = Group(clip, x, y, z, parent, name=clip._name("session " + who))
    if parent is not None:
        parent.kids.append(g)
    clip.disc(r, LINE, z=0.0, parent=g)
    clip.outline(2 * r, 2 * r, MUTED, 0.022, z=0.01, parent=g, radius=r)
    clip.text(who, 0, 0, r * 1.15, WHITE, "center", "heavy", z=0.02, parent=g)
    return g


def level(clip, t, body):
    """The isolation level of the clip, top right, on the line of the kicker."""
    return clip.text(body, 7.4, 4.0, 0.22, WHITE, "right", "medium", z=Z_TOP).show(t)


class LockTag:
    """padlock + session letter + mode, in a box outlined in the state's colour."""

    def __init__(self, clip, who, mode, x, y, state=HELD, size=0.18, align="center", z=Z_FX):
        self.clip, self.state = clip, state
        cw = clip.ADV * size
        s = size * 1.15
        w = 0.14 + s + 0.11 + (len(who) + 1 + len(mode)) * cw + 0.16
        h = size * 2.0
        dx = {"left": w / 2, "right": -w / 2}.get(align, 0.0)
        g = self.g = Group(clip, x + dx, y, z, name=clip._name("lock " + who))
        clip.rect(w, h, PANEL_HI, z=0.0, parent=g, radius=0.09)
        self.edge = clip.outline(w, h, state, 0.028, z=0.01, parent=g, radius=0.09)
        self.icon = padlock(clip, -w / 2 + 0.14 + s / 2, 0.0, s, state, z=0.02, parent=g)
        tx = -w / 2 + 0.14 + s + 0.11
        clip.text(who, tx, 0, size, WHITE, "left", "heavy", z=0.02, parent=g)
        self.mode = clip.text(mode, tx + (len(who) + 1) * cw, 0, size, state, "left", "medium", z=0.02, parent=g)
        self.w, self.h = w, h

    def pop(self, t, wait_until=None, sfx="pop"):
        self.g.pop(t, sfx=sfx)
        if wait_until:
            pulse(self.icon, t + 0.5, wait_until - 0.05)
        return self

    def grant(self, t, sfx="confirm"):
        """Waiting -> held."""
        self.clip.sfx(t, sfx)
        for i in (self.edge, self.icon, self.mode):
            i.tint(t, HELD, 0.25)
        return self

    def release(self, t):
        self.clip.sfx(t, "vanish")
        self.icon.shackle.move_by(t, dy=0.05, dur=0.15)
        self.g.fade(t + 0.15, 0.0, 0.35)
        return self


# ---------------------------------------------------------------------------
# Statements and sessions
# ---------------------------------------------------------------------------
class Stmt:
    """One typed statement. World coordinates; x is the left end of the text."""

    def __init__(self, clip, x, y, body, size, hl_x, hl_w, hl_h, out_x, out_y, out_align, cps=52.0, fill=PANEL):
        self.clip, self.size, self.body, self.fill = clip, size, body, fill
        self.x, self.y = x, y
        self.out_x, self.out_y, self.out_align = out_x, out_y, out_align
        self.hl = clip.rect(hl_w, hl_h, AMBER, x=hl_x, y=y, z=Z_ROW, anchor="left", radius=0.05)
        self.cps = cps
        self.out = None
        self.toks = []
        cw = clip.ADV * size
        for m in re.finditer(r"'[^']*'|[A-Za-z_][A-Za-z_0-9.]*|\d+|\S", body):
            tok = m.group(0)
            self.toks.append(clip.text(tok, x + m.start() * cw, y, size, WHITE,
                                       weight="heavy" if tok in KEYWORDS else "regular", z=Z_TEXT))

    def type(self, t):
        clip, cw, n = self.clip, self.clip.ADV * self.size, len(self.body)
        for k in self.toks:
            k.fade(t, 1.0, 0.0)
        W = n * cw + 0.1
        cover = clip.rect(W, self.size * 1.75, self.fill, x=self.x + W - 0.03, y=self.y, z=Z_TEXT + 0.1, anchor="right")
        cur = clip.rect(cw * 0.95, self.size * 1.15, WHITE, x=self.x + cw / 2, y=self.y, z=Z_TEXT + 0.2)
        cover.fade(t - 0.01, 1.0, 0.0)
        cur.fade(t, 1.0, 0.05)
        for i in range(1, n + 1):
            ti = t + 0.08 + i / self.cps
            if self.body[i - 1] != " ":
                clip.sfx(ti, "type")
            cover.scale_x(ti, max(1e-3, (W - i * cw) / W), 0.0)
            cur.move(ti, x=self.x + i * cw + cw / 2, dur=0.0)
        self.t_done = t + 0.08 + n / self.cps
        cover.fade(self.t_done + 0.01, 0.0, 0.0)
        cur.fade(self.t_done + 0.25, 0.0, 0.15)
        return self

    def result(self, t, body, color=HELD, sfx="note"):
        """The answer of the server (a wait() before it is replaced)."""
        clip = self.clip
        if sfx:
            clip.sfx(t, sfx)
        if self.out is not None:
            self.out.fade(t, 0.0, 0.2)
            self.hl.tint(t, color, 0.2)
            self.hl.fade(t + 0.6, 0.0, 0.5)
            for d in self.dots:
                d.fade(t, 0.0, 0.1)
        self.out = clip.text(body, self.out_x, self.out_y, self.size, color, self.out_align, "bold", z=Z_TEXT)
        self.out.rise(t + 0.1, dy=0.08, dur=0.3)
        self.dots = []
        return self

    def wait(self, t, until, body="waits for A", sfx="mark"):
        """Amber until result(until): the row is highlighted and three dots run."""
        clip = self.clip
        clip.sfx(t, sfx)
        self.hl.fade(t, 0.09, 0.25)
        w = clip.text_w(body, self.size)
        gap = 0.62
        x0 = self.out_x - (w + gap if self.out_align == "right" else 0.0)
        self.out = clip.text(body, x0, self.out_y, self.size, WAIT, "left", "bold", z=Z_TEXT)
        self.out.rise(t, dy=0.08, dur=0.3)
        self.dots = []
        for k in range(3):
            d = clip.disc(0.04, WAIT, x=x0 + w + 0.2 + 0.16 * k, y=self.out_y, z=Z_TEXT, n=20)
            tk = t + 0.2 + 0.14 * k
            while tk + 0.75 < until:
                d.fade(tk, 1.0, 0.18, "sine")
                d.fade(tk + 0.3, 0.15, 0.3, "sine")
                tk += 0.75
            self.dots.append(d)
        return self

    def clear(self, t, dur=0.2):
        for k in self.toks + ([self.out] if self.out else []):
            k.fade(t, 0.0, dur)
        return self


class Lane:
    """One session as a panel; (x, y) is its top left corner. Statements and answers go into numbered
    slots; using the same slot numbers in both lanes keeps the two in time order from top to bottom."""

    def __init__(self, clip, who, x, y=3.55, w=7.2, slots=5, size=0.23, row_h=0.42, sub=None):
        self.clip, self.who, self.x, self.y, self.w, self.size, self.row_h = clip, who, x, y, w, size, row_h
        self.head = 0.56
        self.h = self.head + slots * row_h + 0.1
        self.box = clip.box(w, self.h, PANEL, LINE, 0.025, x=x + w / 2, y=y - self.h / 2, z=Z_PANEL, radius=0.1)
        hy = y - 0.3
        self.badge = badge(clip, who, x + 0.36, hy, 0.18)
        self.name = clip.text("session " + who, x + 0.68, hy, 0.21, WHITE, weight="bold")
        self.sub = clip.text(sub or "transaction %d" % TRX[who], x + 0.68 + 10 * clip.ADV * 0.21, hy, 0.18, MUTED)
        self.state = clip.text("open", x + w - 0.25, hy, 0.18, MUTED, "right", "medium")
        self.sep = clip.bar(w - 0.1, 0.018, LINE, x=x + 0.05, y=y - self.head, z=Z_ROW)

    def show(self, t):
        self.clip.sfx(t, "appear")
        self.box.show(t, 0.3)
        for i in (self.badge, self.name, self.sub, self.state, self.sep):
            i.show(t + 0.08, 0.35)
        return self

    def slot_y(self, s):
        return self.y - self.head - self.row_h * (s + 0.5) - 0.05

    def run(self, t, slot, body, inline=False, cps=52.0):
        """Type a statement into a slot. Its answer goes into the next slot, or at the right end (inline)."""
        y = self.slot_y(slot)
        r = self.x + self.w
        st = Stmt(self.clip, self.x + 0.25, y, body, self.size, self.x + 0.06, self.w - 0.12, self.row_h * 0.88,
                  r - 0.25 if inline else self.x + 0.25 + 2 * self.clip.ADV * self.size,
                  y if inline else self.slot_y(slot + 1), "right" if inline else "left", cps)
        return st.type(t)

    def set_state(self, t, body, color=WHITE):
        self.state = self.state.swap(t, body, color, sfx=None)
        return self


class Strip:
    """One session as a full-width line: letter, statement, answer at the right end."""

    def __init__(self, clip, who, y, x=-7.4, w=14.8, h=0.5, size=0.25):
        self.clip, self.who, self.x, self.y, self.w, self.h, self.size = clip, who, x, y, w, h, size
        self.box = clip.box(w, h, PANEL, LINE, 0.025, x=x + w / 2, y=y, z=Z_PANEL, radius=0.1)
        self.badge = badge(clip, who, x + 0.32, y, 0.17)
        self.cur = None

    def show(self, t):
        self.clip.sfx(t, "appear")
        self.box.show(t, 0.3)
        self.badge.show(t + 0.05, 0.3)
        return self

    def run(self, t, body, cps=56.0):
        """Type a statement; the previous one makes room."""
        if self.cur is not None:
            self.cur.clear(t - 0.22, 0.18)
        r = self.x + self.w
        self.cur = Stmt(self.clip, self.x + 0.72, self.y, body, self.size, self.x + 0.06, self.w - 0.12, self.h * 0.82,
                        r - 0.25, self.y, "right", cps)
        return self.cur.type(t)


# ---------------------------------------------------------------------------
# Lock lists: the lock system (InnoDB), pg_locks (PostgreSQL)
# ---------------------------------------------------------------------------
class LockList:
    """A Table whose last column is the state: granted (GREEN) or waiting (AMBER)."""

    def __init__(self, clip, x, y, cols, capacity=4, title="lock system", note="in memory", size=0.2, row_h=0.4, pad=0.14):
        self.clip = clip
        self.t = Table(clip, x, y, cols, capacity=capacity, title=title, note=note, size=size, row_h=row_h, pad=pad,
                       name="locks")
        self.last = cols[-1][0]

    def show(self, t):
        self.t.show(t)
        return self

    def add(self, t, key, values, state="granted"):
        col = HELD if state == "granted" else WAIT
        self.t.add(key, list(values) + [state], t=t, colors=[None] * len(values) + [col], flash=False)
        self.t.flash(t, key, col, 0.08, hold=0.8 if state == "granted" else None)
        return self

    def grant(self, t, key):
        self.t.set(t, key, self.last, "granted", HELD)
        r = self.t.rows[key]["hl"]
        r.tint(t, HELD, 0.25)
        r.fade(t + 0.9, 0.0, 0.5)
        self.clip.sfx(t, "confirm")
        return self

    def release(self, t, key):
        self.t.remove(t, key)
        return self


# ---------------------------------------------------------------------------
# Index records and gaps
# ---------------------------------------------------------------------------
OWNERS = {1: "atom eve", 2: "invincible", 3: "omni-man", 4: "rex splode", 6: "robot"}
LINE_X = {1: -5.0, 2: -2.55, 3: -0.1, 4: 2.45, 6: 5.0}


class Span:
    """A lock drawn over a record, a gap or both."""

    def __init__(self, clip, x0, x1, y, h, state, lw=0.04, radius=0.1, alpha=0.09):
        self.clip, self.alpha = clip, alpha
        self.x0, self.x1, self.y, self.h = x0, x1, y, h
        self.fill = clip.rect(x1 - x0, h, state, x=x0, y=y, z=Z_TEXT + 0.2, radius=radius, anchor="left")
        self.edge = clip.outline(x1 - x0, h, state, lw, x=(x0 + x1) / 2, y=y, z=Z_TEXT + 0.21, radius=radius)

    def show(self, t, dur=0.35, sfx="mark"):
        if sfx:
            self.clip.sfx(t, sfx)
        self.fill.set_scale_now(0.05, 1.0)
        self.fill.fade(t, self.alpha, 0.1)
        self.fill.scale_x(t, 1.0, dur, "out")
        self.edge.fade(t + dur * 0.5, 1.0, dur * 0.7)
        return self

    def tint(self, t, color, dur=0.25):
        self.fill.tint(t, color, dur)
        self.edge.tint(t, color, dur)
        return self

    def move_y(self, t, y, dur=0.5, ease="inout"):
        self.fill.move(t, y=y, dur=dur, ease=ease)
        self.edge.move(t, y=y, dur=dur, ease=ease)
        self.y = y
        return self

    def hide(self, t, dur=0.35):
        self.fill.fade(t, 0.0, dur)
        self.edge.fade(t, 0.0, dur)
        return self


class IndexLine:
    """Records as boxes on an axis, in key order, with room between them for the gaps."""

    def __init__(self, clip, y, xs=LINE_X, ids=(1, 2, 3, 6), w=1.5, h=0.95, x0=-7.3, x1=7.3, names=True, gap_labels=True):
        self.clip, self.y, self.xs, self.w, self.h, self.x0, self.x1 = clip, y, xs, w, h, x0, x1
        self.names = names
        self.axis = clip.bar(x1 - x0, 0.03, LINE, x=x0, y=y, z=Z_PANEL - 0.2)
        self.axis.set_scale_now(0.001, 1.0)
        self.rec = {i: self.make(i) for i in ids}
        self.ids = list(ids)
        self.labels = []
        if gap_labels:
            for a, b in zip(self.ids, self.ids[1:]):
                p, q = self.gap(a, b)
                body = "gap (%d, %d)" % (a, b) if q - p > 1.6 else "(%d, %d)" % (a, b)
                self.labels.append(clip.text(body, (p + q) / 2, y - 0.18, 0.17, MUTED, "center"))

    def make(self, i, x=None, y=None, stroke=LINE):
        g = self.clip.box(self.w, self.h, PANEL, stroke, 0.028, x=self.xs[i] if x is None else x,
                          y=self.y if y is None else y, z=Z_PANEL, radius=0.1)
        self.clip.text("id %d" % i, 0, 0.16 if self.names else 0, 0.24, WHITE, "center", "bold", z=0.1, parent=g)
        if self.names:
            self.clip.text(OWNERS[i], 0, -0.2, 0.17, MUTED, "center", z=0.1, parent=g)
        return g

    def show(self, t):
        self.clip.sfx(t, "appear")
        self.axis.show(t, 0.1)
        self.axis.scale_x(t, 1.0, 0.6)
        for k, i in enumerate(self.ids):
            self.rec[i].rise(t + 0.1 + 0.08 * k)
        for k, l in enumerate(self.labels):
            l.show(t + 0.5 + 0.05 * k)
        return self

    def gap(self, a, b):
        """x range of the space between two records (None = the end of the axis)."""
        p = self.x0 if a is None else self.xs[a] + self.w / 2
        q = self.x1 if b is None else self.xs[b] - self.w / 2
        return p, q

    def record_lock(self, i, state=HELD, m=0.06):
        x = self.xs[i]
        return Span(self.clip, x - self.w / 2 - m, x + self.w / 2 + m, self.y, self.h + 2 * m, state)

    def gap_lock(self, a, b, state=HELD, m=0.08):
        p, q = self.gap(a, b)
        return Span(self.clip, p + m, q - m, self.y, self.h * 0.72, state)

    def next_key(self, a, b, state=HELD, m=0.06):
        p, _ = self.gap(a, b)
        return Span(self.clip, p + m + 0.02, self.xs[b] + self.w / 2 + m, self.y, self.h + 2 * m, state)


# ---------------------------------------------------------------------------
# The accounts table of this article: ids 1, 2, 3 and 6
# ---------------------------------------------------------------------------
HEAP4 = START_ROWS + [(4, 750, 0, "(0,4)", 6, "robot", 600, "live")]
INNO4 = INNO_ROWS + [(6, 750, "-", "robot", 600, "live")]


def fit(clip, cols, width, pad=0.14):
    """The text size at which a Table with these columns is exactly this wide."""
    return (width - 2 * pad * len(cols)) / (sum(c[1] for c in cols) * clip.ADV)


def heap_size(clip, names, width, pad=0.14):
    return fit(clip, pick_cols(HEAP_COLS, names), width, pad)


def inno_size(clip, names, width, pad=0.14):
    return fit(clip, pick_cols(INNO_COLS, names), width, pad)


def ring(clip, table, key, col, color):
    """An outline around one cell (Shape: pop / fade it)."""
    c = table.cols[table.col_index(col)]
    x, y = table.cell(key, col)
    return clip.outline(c["w"] - 0.06, table.row_h * 0.86, color, 0.032, x=x, y=y, z=Z_FX, radius=0.08)


def add_undo(iv, u, t):
    """iv.add_undo without the amber of the shared view (amber means waiting in this topic)."""
    row = iv.add_undo(u, t=t, flash=False)
    for c in row["cells"][1:]:
        c.obj.color = lin(WHITE) + (0.0,)
    return row


def changed(t, table, key, hold=0.8):
    """Flash a row that was just written (white: red is kept for errors here)."""
    table.flash(t, key, WHITE, 0.06, hold=hold)


def old_version(t, table, key, keep=("xmax",)):
    """Grey out a replaced version, except the named columns."""
    table.tint_row(t, key, DIM, 0.4, cols=[c["name"] for c in table.cols if c["name"] not in keep])
