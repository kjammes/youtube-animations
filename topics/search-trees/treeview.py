"""
Widgets of the search-trees topic.

  ArrayView  a sorted array with lo / mid / hi markers (binary search)
  TreeView   a B-tree or B+ tree drawn as pages with a fixed number of key slots.
             goto() animates from one tree to the next: nodes and keys that exist
             in both move, new ones appear, the others leave. Every tree is
             checked against the ordering rules when the clip is built.

Colours: RED = being read or changed now, GREEN = found / in the result,
AMBER = too full or too empty, BLUE = pointers and separators (copies of keys).
"""
import math

from animkit import *

VALUES = [4, 7, 11, 18, 23, 27, 34, 41, 42, 49, 51, 53, 60, 61, 64]      # the array in the article's widget


# ---------------------------------------------------------------------------
# Sorted array
# ---------------------------------------------------------------------------
class ArrayView:
    def __init__(self, clip, values=VALUES, y=0.6, cell=0.86, gap=0.08, size=0.34):
        self.clip, self.values, self.y, self.cell, self.gap = clip, values, y, cell, gap
        n = len(values)
        self.x0 = -(n * cell + (n - 1) * gap) / 2 + cell / 2
        self.cells, self.idx = [], []
        for i, v in enumerate(values):
            g = clip.box(cell, cell, PANEL, LINE, 0.03, x=self.cx(i), y=y, radius=0.08)
            g.num = clip.text(str(v), 0, 0, size, WHITE, "center", "bold", z=0.1, parent=g)
            self.cells.append(g)
            self.idx.append(clip.text(str(i), self.cx(i), y + cell / 2 + 0.2, 0.18, MUTED, "center", "medium"))
        self.marks = {}

    def cx(self, i):
        return self.x0 + i * (self.cell + self.gap)

    def show(self, t, gap=0.04):
        self.clip.sfx(t, "appear")
        for i, (c, ix) in enumerate(zip(self.cells, self.idx)):
            c.rise(t + gap * i, dy=0.2, dur=0.35)
            ix.show(t + gap * i + 0.1)
        return self

    def marker(self, t, name, i, color=WHITE, row=0, dur=0.4):
        """lo / hi / mid label under the array. The first call pops it in, later calls slide it."""
        x = self.cx(i) + {"lo": -0.2, "hi": 0.2}.get(name, 0.0)      # lo and hi can share a cell
        if name not in self.marks:
            y = self.y - self.cell / 2 - 0.42 - 0.42 * row
            g = Group(self.clip, x, y, Z_FX, name="mark " + name)
            h = 0.42 * row
            self.clip.bar(h + 0.14, 0.025, color, x=0, y=0.16, z=0, parent=g).obj.rotation_euler[2] = math.pi / 2
            self.clip.text(name, 0, 0, 0.22, color, "center", "bold", z=0.1, parent=g)
            g.pop(t, sfx="tick" if name == "mid" else "pop")
            self.marks[name] = g
        else:
            self.marks[name].move(t, x=x, dur=dur, ease="inout")
            self.clip.sfx(t + dur * 0.5, "tick")
        return self.marks[name]

    def look(self, t, i, color=RED):
        """The middle cell is being compared."""
        c = self.cells[i]
        c.kids[1].tint(t, color, 0.15)
        c.num.tint(t, color, 0.15)

    def drop(self, t, lo, hi, gap=0.03):
        """Cells lo..hi are thrown away."""
        for k, i in enumerate(range(lo, hi + 1)):
            c = self.cells[i]
            c.kids[1].tint(t + gap * k, LINE, 0.25)
            c.num.tint(t + gap * k, DIM, 0.25)
            c.fade(t + gap * k, 0.45, 0.3)
            self.idx[i].fade(t + gap * k, 0.35, 0.3)

    def found(self, t, i):
        c = self.cells[i]
        c.kids[0].tint(t, GREEN, 0.2)
        c.kids[1].tint(t, GREEN, 0.2)
        c.num.tint(t, BG, 0.2)
        c.scale(t, 1.12, 0.3, "back")
        self.clip.sfx(t, "confirm")


# ---------------------------------------------------------------------------
# Trees
# ---------------------------------------------------------------------------
class N:
    """One node of a tree: a name (its identity across goto), its keys, its children."""

    def __init__(self, name, keys, *kids):
        self.name, self.keys, self.kids = name, list(keys), list(kids)

    def walk(self):
        yield self
        for k in self.kids:
            yield from k.walk()


def btree():
    """The B-tree of the article's widget: 14 keys, at most 3 per node."""
    return N("r", [64],
             N("a", [32, 38], N("l1", [8, 10]), N("l2", [34]), N("l3", [39, 61, 63])),
             N("b", [80], N("l4", [67, 69, 74]), N("l5", [82])))


def bplus():
    """The B+ tree of the article's widget: the same 14 keys."""
    return N("r", [64],
             N("a", [32, 38, 61], N("l1", [8, 10]), N("l2", [32, 34]), N("l3", [38, 39]), N("l4", [61, 63])),
             N("b", [69, 80], N("l5", [64, 67]), N("l6", [69, 74]), N("l7", [80, 82])))


def check_tree(root, plus):
    """Raise when a tree breaks the ordering or balance rules."""
    depths = set()

    def go(n, lo, hi, d):
        if n.keys != sorted(n.keys):
            raise ValueError("%s: keys out of order %s" % (n.name, n.keys))
        for k in n.keys:
            if (lo is not None and (k < lo if plus else k <= lo)) or (hi is not None and k >= hi):
                raise ValueError("%s: key %s outside (%s, %s)" % (n.name, k, lo, hi))
        if not n.kids:
            depths.add(d)
            return
        if len(n.kids) != len(n.keys) + 1:
            raise ValueError("%s: %d keys, %d children" % (n.name, len(n.keys), len(n.kids)))
        b = [lo] + n.keys + [hi]
        for i, c in enumerate(n.kids):
            go(c, b[i], b[i + 1], d + 1)

    go(root, None, None, 0)
    if len(depths) != 1:
        raise ValueError("leaves at different depths %s" % depths)


class TreeView:
    def __init__(self, clip, root, plus=False, ys=(1.9, 0.25, -1.4), slots=3, leaf_gap=0.42, k=1.0, width=14.6,
                 cx=0.0, chain=None):
        # k scales the nodes: 1.0 fits 8 leaves, 1.25 fits 6
        self.SW, self.PAD, self.H, size = 0.47 * k, 0.06 * k, 0.62 * k, 0.29 * k
        self.clip, self.plus, self.ys, self.slots, self.leaf_gap, self.size = clip, plus, ys, slots, leaf_gap, size
        self.width, self.cx = width, cx
        self.W = slots * self.SW + 2 * self.PAD
        self.chain_on = plus if chain is None else chain
        self.root = None
        self.nodes, self.keys, self.edges, self.links, self.pos = {}, {}, {}, {}, {}
        self.t_shown = None
        self._place(root)

    # --- layout -----------------------------------------------------------------
    def _layout(self, root):
        depth = {}
        leaves = []

        def go(n, d):
            depth[n.name] = d
            for k in n.kids:
                go(k, d + 1)
            if not n.kids:
                leaves.append(n)

        go(root, 0)
        self.levels = max(depth.values()) + 1
        ys = self.ys[len(self.ys) - self.levels:]          # leaves keep their level when the tree grows or shrinks
        n = len(leaves)
        # leaves of different parents sit a bit further apart
        groups, x, pos = {}, 0.0, {}
        gap = self.leaf_gap
        if n * self.W + (n - 1) * gap > self.width:
            gap = (self.width - n * self.W) / (n - 1)
        for i, l in enumerate(leaves):
            pos[l.name] = x
            x += self.W + gap
        shift = self.cx - (x - gap - self.W) / 2
        out = {l.name: (pos[l.name] + shift, ys[depth[l.name]]) for l in leaves}

        def up(m):
            for k in m.kids:
                up(k)
            if m.kids:
                out[m.name] = ((out[m.kids[0].name][0] + out[m.kids[-1].name][0]) / 2, ys[depth[m.name]])

        up(root)
        return out, [l.name for l in leaves]

    def slot_x(self, name, i, n, pos=None):
        """Centre x of key i in a node with n keys (n > slots squeezes them)."""
        x, _ = (pos or self.pos)[name]
        sw = self.SW if n <= self.slots else self.slots * self.SW / n
        return x - self.W / 2 + self.PAD + sw * (i + 0.5)

    def gap_x(self, name, i, n, pos=None):
        x, _ = (pos or self.pos)[name]
        sw = self.SW if n <= self.slots else self.slots * self.SW / n
        return x - self.W / 2 + self.PAD + sw * i

    def _kid(self, node, key):
        """Identity of a key: in a B+ tree the separators are separate items."""
        return ("S", key) if (self.plus and node.kids) else ("K", key)

    # --- building blocks ----------------------------------------------------------
    def _new_node(self, name, x, y):
        c = self.clip
        g = c.box(self.W, self.H, PANEL, LINE, 0.03, x=x, y=y, z=Z_PANEL, radius=0.08, name="node " + name)
        for i in range(1, self.slots):
            c.rect(0.015, self.H * 0.55, LINE, x=-self.W / 2 + self.PAD + i * self.SW, y=0, z=0.02, parent=g)
        return g

    def _new_key(self, kid, x, y, color=None):
        c = self.clip
        g = Group(c, x, y, Z_TEXT, name=c._name("key %s%s" % kid))
        g.hl = c.rect(self.SW - 0.06, self.H - 0.12, RED, z=0.0, parent=g, radius=0.05, follow=False)
        g.txt = c.text(str(kid[1]), 0, 0, self.size, color or (BLUE if kid[0] == "S" else WHITE), "center", "bold", z=0.1,
                       parent=g)
        g.base = color or (BLUE if kid[0] == "S" else WHITE)
        return g

    def _edge(self, p0, p1):
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        b = self.clip.bar(L, 0.028, DIM, x=p0[0], y=p0[1], z=Z_PANEL - 0.2)
        b.obj.rotation_euler[2] = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        b.length = L
        return b

    def _move_edge(self, t, b, p0, p1, dur):
        """An edge follows the two nodes it connects."""
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        b.move(t, x=p0[0], y=p0[1], dur=dur, ease="inout")
        b.rotate(t, math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])), dur, "inout")
        b.scale_x(t, L / b.length, dur, "inout")

    def _edges_for(self, root, pos):
        out = {}
        for n in root.walk():
            for i, k in enumerate(n.kids):
                p0 = (self.gap_x(n.name, i, len(n.keys), pos), pos[n.name][1] - self.H / 2)
                p1 = (pos[k.name][0], pos[k.name][1] + self.H / 2)
                out[k.name] = (n.name, i, p0, p1)
        return out

    def _place(self, root):
        check_tree(root, self.plus)
        self.root = root
        self.pos, self.leaf_order = self._layout(root)
        for n in root.walk():
            x, y = self.pos[n.name]
            self.nodes[n.name] = self._new_node(n.name, x, y)
            for i, k in enumerate(n.keys):
                self.keys[self._kid(n, k)] = self._new_key(self._kid(n, k), self.slot_x(n.name, i, len(n.keys)), y)
        for child, (pn, i, p0, p1) in self._edges_for(root, self.pos).items():
            self.edges[child] = (self._edge(p0, p1), (pn, i, p0, p1))
        if self.chain_on:
            self._chain_items(self.leaf_order, self.pos)

    def _chain_items(self, order, pos):
        for a, b in zip(order, order[1:]):
            key = (a, b, round(pos[a][0], 3), round(pos[b][0], 3))
            if key not in self.links:
                p0 = (pos[a][0] + self.W / 2 + 0.03, pos[a][1])
                p1 = (pos[b][0] - self.W / 2 - 0.03, pos[b][1])
                self.links[key] = self.clip.arrow(p0, p1, color=BLUE, width=0.03, head=0.11)

    # --- timeline -------------------------------------------------------------------
    def show(self, t, gap=0.18, chain=True):
        """Level by level, from the root down."""
        self.clip.sfx(t, "appear")
        for d in range(self.levels):
            y = self.ys[len(self.ys) - self.levels + d]
            for j, n in enumerate([n for n in self.root.walk() if self.pos[n.name][1] == y]):
                ti = t + gap * d + 0.03 * j
                self.nodes[n.name].show(ti, 0.3)
                for k in n.keys:
                    self.keys[self._kid(n, k)].show(ti + 0.08, 0.3)
                if n.name in self.edges:
                    self.edges[n.name][0].show(ti, 0.3)
        if chain:
            self.show_chain(t + gap * self.levels)
        return self

    def show_chain(self, t, gap=0.06, sfx=None):
        for i, a in enumerate(self.links.values()):
            a.draw(t + gap * i, 0.25, sfx=sfx)

    def goto(self, t, root, dur=0.6, sources=None, into=None, check=True, sfx="whoosh", key_from=None, new_color=RED):
        """Animate to the tree `root`.
        sources {new node: node it splits off from}; into {vanishing node: node it merges into};
        key_from {key identity: identity it is copied from}, e.g. {("S", 34): ("K", 34)} for a copy going up."""
        sources, into, key_from = sources or {}, into or {}, key_from or {}
        if check:
            check_tree(root, self.plus)
        old_pos = self.pos
        old_keys = dict(self.keys)
        pos, order = self._layout(root)
        names = {n.name for n in root.walk()}
        if sfx:
            self.clip.sfx(t, sfx)
        # edges follow their nodes; edges of new nodes and changed leaf links come in after the move
        want = self._edges_for(root, pos)
        for child, (b, spec) in list(self.edges.items()):
            if child not in want:
                b.fade(t, 0.0, 0.15)
                del self.edges[child]
            elif want[child] != spec:
                self._move_edge(t, b, want[child][2], want[child][3], dur)
                self.edges[child] = (b, want[child])
        for child, spec in want.items():
            if child not in self.edges:
                b = self._edge(spec[2], spec[3])
                b.fade(t + dur, 1.0, 0.25)
                self.edges[child] = (b, spec)
        if self.chain_on:
            old_links = dict(self.links)
            self.links = {}
            self._chain_items_keep(order, pos, old_links, t, dur)
        # nodes
        for name in names:
            x, y = pos[name]
            if name in self.nodes:
                if old_pos[name] != (x, y):
                    self.nodes[name].move(t, x=x, y=y, dur=dur, ease="inout")
            else:
                src = sources.get(name)
                sx, sy = old_pos[src] if src else (x, y)
                g = self.nodes[name] = self._new_node(name, sx, sy)
                g.fade(t, 1.0, 0.2)
                if src:
                    g.move(t, x=x, y=y, dur=dur, ease="inout")
        for name in [n for n in self.nodes if n not in names]:
            g = self.nodes.pop(name)
            if name in into:
                g.move(t, x=pos[into[name]][0], y=pos[into[name]][1], dur=dur, ease="inout")
                g.fade(t + dur * 0.6, 0.0, dur * 0.4)
            else:
                g.fade(t, 0.0, 0.3)
        # keys
        keep = {}
        for n in root.walk():
            for i, k in enumerate(n.keys):
                kid = self._kid(n, k)
                x, y = self.slot_x(n.name, i, len(n.keys), pos), pos[n.name][1]
                if kid in self.keys:
                    g = self.keys[kid]
                    if abs(g.x - x) > 1e-4 or abs(g.y - y) > 1e-4:
                        g.move(t, x=x, y=y, dur=dur, ease="inout")
                elif kid in key_from:
                    s = old_keys[key_from[kid]]
                    g = self._new_key(kid, s.x if key_from[kid] not in keep else keep[key_from[kid]][1],
                                      s.y if key_from[kid] not in keep else keep[key_from[kid]][2])
                    g.fade(t, 1.0, 0.1)
                    g.move(t, x=x, y=y, dur=dur, ease="inout")
                else:
                    g = self._new_key(kid, x, y)
                    g.txt.obj.color[:3] = lin(new_color)
                    g.pop(t + 0.1)
                keep[kid] = (g, x, y)
        for kid in [k for k in self.keys if k not in keep]:
            self.keys[kid].fade(t, 0.0, 0.25)
            self.keys[kid].hl.fade(t, 0.0, 0.25)
        self.keys = {k: v[0] for k, v in keep.items()}
        self.pos, self.root, self.leaf_order = pos, root, order
        return self

    def _chain_items_keep(self, order, pos, old, t, dur):
        want = [(a, b, round(pos[a][0], 3), round(pos[b][0], 3)) for a, b in zip(order, order[1:])]
        for k, a in old.items():
            if k in want:
                self.links[k] = a
            else:
                a.fade(t, 0.0, 0.15)
        before = set(self.links)
        self._chain_items(order, pos)
        for k in self.links:
            if k not in before:
                self.links[k].draw(t + dur, 0.25, sfx=None)

    # --- emphasis ----------------------------------------------------------------------
    def outline(self, t, name, color=RED, dur=0.2):
        self.nodes[name].kids[1].tint(t, color, dur)
        return self

    def read(self, t, name, color=RED):
        """This node (one page) is read now."""
        self.clip.sfx(t, "tick")
        return self.outline(t, name, color)

    def rest(self, t, name=None):
        for n in ([name] if name else list(self.nodes)):
            self.outline(t, n, LINE, 0.3)
        if name is None:                                # the search path goes grey again too
            for c in [c for c, (b, _) in self.edges.items() if getattr(b, "hot", False)]:
                self.edge(t, c, DIM)
        return self

    def key(self, name, k):
        """The key item k in node `name` (needed in a B+ tree, where a key can exist twice)."""
        n = next(n for n in self.root.walk() if n.name == name)
        return self.keys[self._kid(n, k)]

    def light(self, t, name, k, color=RED, a=0.9, hold=None):
        """Fill a key's slot; the digits go dark. hold=seconds puts it back."""
        g = self.key(name, k)
        g.hl.tint(t, color, 0.01)
        g.hl.fade(t, a, 0.15)
        g.txt.tint(t, BG, 0.15)
        if hold is not None:
            self.unlight(t + 0.15 + hold, name, k)
        return self

    def unlight(self, t, name, k, color=None):
        g = self.key(name, k)
        g.hl.fade(t, 0.0, 0.25)
        g.txt.tint(t, color or g.base, 0.25)
        return self

    def edge(self, t, child, color=RED, dur=0.2):
        b = self.edges[child][0]
        b.tint(t, color, dur)
        b.hot = color is not DIM
        return self

    def below(self, name, dy=0.62):
        """A point under a node, for notes."""
        x, y = self.pos[name]
        return x, y - dy

    def above(self, name, dy=0.62):
        x, y = self.pos[name]
        return x, y + dy


class Counter:
    """'page reads  3' at the top right."""

    def __init__(self, clip, t, label="page reads", x=7.3, y=2.75, size=0.26, color=WHITE):
        self.clip = clip
        self.num = clip.text("0", x, y, size * 1.5, color, "right", "heavy")
        self.lab = clip.text(label, x - 0.95, y, size, MUTED, "right", "medium")
        self.num.show(t)
        self.lab.show(t)

    def set(self, t, v, color=WHITE):
        self.num = self.num.swap(t, str(v), color, dur=0.25, sfx=None)
        return self


class Status:
    """One line under the tree that says what just happened; say() replaces it."""

    def __init__(self, clip, y=-2.6, size=0.28):
        self.clip, self.y, self.size, self.cur = clip, y, size, None

    def say(self, t, body, color=WHITE, sfx="note"):
        if self.cur is not None:
            self.cur.fade(t, 0.0, 0.18)
        self.cur = self.clip.text(body, 0, self.y, self.size, color, "center", "bold", z=Z_FX)
        self.cur.rise(t + 0.12, dy=0.12, dur=0.3, sfx=sfx)
        return self.cur

    def clear(self, t):
        if self.cur is not None:
            self.cur.fade(t, 0.0, 0.2)
        self.cur = None


def op(clip, t, body, color=RED, x=-7.3, y=2.75, size=0.4):
    """The operation being run ("insert 44"), top left under the kicker."""
    o = clip.text(body, x, y, size, color, "left", "heavy", z=Z_FX)
    o.rise(t, sfx="pop")
    return o


def code(clip, t, lines, x, y, size=0.22, lh=0.36, gap=0.05):
    """A block of Java. Returns (highlight bar, y of each line); move the bar with bar.move(t, y=ys[i])."""
    import re
    kw = {"static", "int", "while", "if", "else", "return", "boolean"}
    cw = clip.ADV * size
    w = max(len(l) for l in lines) * cw + 0.7
    h = len(lines) * lh + 0.4
    g = clip.box(w, h, PANEL, LINE, 0.025, x=x + w / 2, y=y - h / 2, radius=0.1)
    g.show(t)
    clip.sfx(t, "appear")
    ys = [y - 0.2 - lh * (i + 0.5) for i in range(len(lines))]
    bar = clip.rect(w - 0.12, lh * 0.94, RED, x=x + w / 2, y=ys[0], z=Z_ROW - 0.05, radius=0.05)
    for i, l in enumerate(lines):
        for m in re.finditer(r"[A-Za-z]+|\d+|\S", l):
            tok = m.group(0)
            col = RED if tok in kw else AMBER if tok.isdigit() else WHITE
            s = clip.text(tok, x + 0.35 + m.start() * cw, ys[i], size, col, weight="bold" if tok in kw else "medium")
            s.show(t + 0.15 + gap * i, 0.25)
    return bar, ys
