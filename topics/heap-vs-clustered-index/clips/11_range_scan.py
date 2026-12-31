"""11 · A range of primary keys: one heap visit per entry against rows read in order.

Article: "Reading by primary key" (WHERE id BETWEEN 1000 AND 2000, correlation,
CLUSTER). Shows the first 8 rows of the range.
"""
from animkit import *
from sideview import *

clip = Clip("11_range_scan", "a range of primary keys", number=11)
engines(clip, 0.2, y=2.5)
sql = clip.sql(0.3, "SELECT * FROM accounts WHERE id BETWEEN 1000 AND 2000;", prompt="sql>", type_cps=42)
t = sql.t_done + 0.15
KEYS = list(range(1000, 1008))
PW, PITCH = 1.62, 1.77

# --- PostgreSQL: the index leaves, then 8 heap pages -------------------------
clip.text("accounts_pkey leaves", PGX, 2.05, 0.2, WHITE, weight="bold").show(0.4)
strip = {}
for i, k in enumerate(KEYS):
    strip[k] = Chip(clip, 0.8, 0.36, str(k), PGX + 0.42 + 0.88 * i, 1.68, size=0.19, align="center")
    strip[k].show(0.45 + 0.04 * i)
clip.text("heap", PGX, 1.12, 0.2, WHITE, weight="bold").show(0.5)
heap = []
for i in range(8):
    p = PageBox(clip, PGX + PW / 2 + (i % 4) * PITCH, 0.88 - 1.72 * (i // 4), PW, 4, ch=0.3, gap=0.05, pad=0.1)
    p.show(0.5 + 0.03 * i)
    heap.append(p)
spot = dict(zip([(0, 1), (5, 2), (2, 0), (7, 3), (4, 1), (1, 2), (6, 0), (3, 3)], KEYS))
FREE = (7, 2)
at = {}
for i, p in enumerate(heap):
    for s in range(4):
        if (i, s) == FREE:
            continue
        x, y = p.slot(s)
        k = spot.get((i, s))
        c = Chip(clip, p.cw, p.ch, str(k) if k else "", x, y, size=0.18, tail="row" if k else None)
        if not k:
            c.tail = clip.bar(p.cw - 0.2, 0.08, LINE, x=-p.cw / 2 + 0.1, y=0, z=0.02, parent=c)
        c.show(0.55 + 0.03 * i)
        at[(i, s)] = c

# --- InnoDB: the same keys are neighbours in two leaf pages -------------------
clip.text("PRIMARY", INX, 2.05, 0.2, WHITE, weight="bold").show(0.5)
root = clip.box(1.5, 0.42, PANEL_HI, MUTED, 0.025, x=R_CX, y=1.6, radius=0.07)
clip.text("1000 | 1004 | …", 0, 0, 0.17, WHITE, "center", "bold", z=0.1, parent=root)
root.show(0.5)
leaves, lc = [], {}
for i in range(4):
    p = PageBox(clip, INX + PW / 2 + i * PITCH, 0.7, PW, 4, ch=0.42, gap=0.07, pad=0.12)
    p.show(0.55 + 0.05 * i)
    leaves.append(p)
    for s in range(4):
        k = 996 + 4 * i + s
        x, y = p.slot(s)
        lc[k] = Chip(clip, p.cw, p.ch, str(k), x, y, size=0.19, tail="row", color=WHITE if k in KEYS else MUTED)
        lc[k].show(0.6 + 0.05 * i + 0.03 * s)
ln = [clip.line((R_CX + (i - 1.5) * 0.35, 1.37), (p.cx, 0.73), MUTED, 0.02, z=Z_PANEL - 0.1) for i, p in enumerate(leaves)]
for l in ln:
    l.draw(0.7, 0.3)

tp = Tally(clip, PGX, [("rows", 0), ("heap pages read", 0)], y=-3.05).show(0.8)
ti = Tally(clip, INX, [("rows", 0), ("leaf pages read", 0)], y=-3.05).show(0.9)

clip.steps([
    (0.6, "the first 8 rows of the range"),
    (t, "PostgreSQL walks the index leaves: one heap visit per entry"),
    (t + 2.9, "this heap drifted out of key order: 8 rows, 8 pages"),
    (t + 4.6, "InnoDB walks the clustered index leaves. The rows are in them."),
    (t + 6.9, "CLUSTER sorts the heap once: the same 8 rows on 2 pages"),
    (t + 9.2, "but it is not kept sorted: an update moves a row away again"),
])

DT = 0.29
where = {k: pos for pos, k in spot.items()}
for i, k in enumerate(KEYS):
    ti0 = t + 0.25 + DT * i
    pi, s = where[k]
    c, p = at[(pi, s)], heap[pi]
    strip[k].solid(ti0, RED, 0.1)
    strip[k].plain(ti0 + 0.4, edge=MUTED)
    x, y = p.slot(s)
    a = clip.arrow((strip[k].x, 1.68 - 0.2), (x, y + 0.17), (0, -0.4), (0, 0.4), color=RED, width=0.03, head=0.12)
    a.draw(ti0, 0.2, sfx=None)
    a.fade(ti0 + 0.4, 0.0, 0.15)
    c.solid(ti0 + 0.18, RED, 0.1)
    c.plain(ti0 + 0.6, edge=GREEN)
    p.edge.tint(ti0 + 0.18, RED, 0.15)
    clip.sfx(ti0 + 0.18, "tick")
    tp.nums[1] = tp.nums[1].swap(ti0 + 0.02, str(i + 1), RED, dur=0.25, sfx=None)
tp.nums[0] = tp.nums[0].swap(t + 2.6, "8", WHITE)

u = t + 4.6
root.kids[1].tint(u + 0.1, RED, 0.2)
ln[1].tint(u + 0.3, RED, 0.2)
clip.sfx(u + 0.1, "tick")
for i, k in enumerate(KEYS):
    ti0 = u + 0.5 + 0.13 * i
    lc[k].solid(ti0, RED, 0.08)
    lc[k].plain(ti0 + 0.3, edge=GREEN)
    clip.sfx(ti0, "tick")
    if i % 4 == 0:
        leaves[1 + i // 4].edge.tint(ti0, RED, 0.15)
        ti.nums[1] = ti.nums[1].swap(ti0, str(1 + i // 4), GREEN, dur=0.25)
ti.nums[0] = ti.nums[0].swap(u + 1.6, "8", WHITE)
root.kids[1].tint(u + 1.5, MUTED, 0.3)
ln[1].tint(u + 1.5, MUTED, 0.3)
clip.note(u + 1.8, "neighbouring keys are neighbouring rows", R_CX, -1.95, 0.22, WHITE, "center")

# CLUSTER: rows change places until 1000..1007 fill pages 2 and 3 of the heap
v = t + 6.9
pill = clip.pill("CLUSTER", L_X1 - 0.3, 1.12, 0.19, PANEL_HI, WHITE, align="right")
pill.pop(v + 0.1)
dest = [(1, s) for s in range(4)] + [(2, s) for s in range(4)]
start = {id(c): pos for pos, c in at.items()}
for k, d in zip(KEYS, dest):
    cur = next(pos for pos, c in at.items() if c.txt.body == str(k))
    at[cur], at[d] = at[d], at[cur]
for pos, c in at.items():
    if start[id(c)] != pos:
        x, y = heap[pos[0]].slot(pos[1])
        c.move(v + 0.35, x=x, y=y, dur=0.8, ease="inout")
clip.sfx(v + 0.35, "whoosh")
for i, p in enumerate(heap):
    p.edge.tint(v + 0.9, RED if i in (1, 2) else LINE, 0.3)
tp.nums[1] = tp.nums[1].swap(v + 1.3, "2", GREEN, sfx="confirm")

w = t + 9.2
c = at[(1, 2)]                                # 1002: its new version goes to the page with room
x, y = heap[FREE[0]].slot(FREE[1])
c.outline(w + 0.2, AMBER, text=True)
n = Chip(clip, heap[7].cw, 0.3, "1002", c.x, c.y, size=0.18, tail="row", z=Z_ROW + 0.2)
n.solid(0.0, RED, 0.01)
n.fade(w + 0.3, 1.0, 0.1)
n.move(w + 0.4, x=x, y=y, dur=0.6, ease="inout")
clip.sfx(w + 0.4, "whoosh")
heap[7].edge.tint(w + 0.9, RED, 0.2)
tp.nums[1] = tp.nums[1].swap(w + 1.0, "3", RED)
clip.finish(hold=1.7)
