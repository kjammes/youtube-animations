"""02 · The write-ahead rule in three moves.

Article: "Log first, page later" and its figure: (1) a change edits the page and adds a record to the log
buffer, (2) the buffer is flushed to the log file at commit, (3) the page is written later.
"""
from animkit import *
from logview import *

clip = Clip("02_write_ahead_rule", "log first, page later", number=2)
M, D = regions(clip, 0.15, y0=3.45, gap=1.7)


def tray(x, y, title, sub):
    g = clip.box(5.9, 0.95, PANEL, LINE, 0.025, x=x, y=y, radius=0.1)
    clip.text(title, -2.93, 0.77, 0.25, WHITE, weight="bold", parent=g, z=0.1)
    clip.text(sub, -2.93 + (len(title) + 1) * clip.ADV * 0.25, 0.77, 0.2, MUTED, parent=g, z=0.1)
    return g


def chip(x, y, body, color, w=2.55):
    g = Group(clip, x, y, Z_ROW, name=clip._name("record"))
    clip.rect(w, 0.6, PANEL_HI, parent=g, z=0, radius=0.07)
    g.edge = clip.outline(w, 0.6, color, 0.03, parent=g, z=0.02, radius=0.07)
    g.txt = clip.text(body, 0, 0, 0.21, WHITE, "center", "medium", parent=g, z=0.1)
    return g


LY = 1.45
buf = tray(M.cx, LY, "log buffer", "new records")
fil = tray(D.cx, LY, "log file", "durable")
buf.show(0.3)
fil.show(0.4)
olds = [chip(fil.x - 2.45 + 0.82 * i, LY, "", GREEN, 0.74) for i in range(3)]
for i, o in enumerate(olds):
    o.show(0.55 + 0.06 * i)

S = dict(size=0.27, row_h=0.46, pad=0.2, capacity=3)
cols = [("id", 3, "right"), ("owner", 26, "left"), ("balance", 13, "right")]
W = sum(n * clip.ADV * 0.27 + 0.4 for _, n, _ in cols)
mem = Page(clip, M.cx - W / 2, -0.75, cols, ROWS, title="data page", where="in memory", **S)
disk = Page(clip, D.cx - W / 2, -0.75, cols, ROWS, title="data file", where="the table, as last written", **S)
mem.show(0.45)
disk.show(0.55)


def badge(t, n, x, y):
    g = Group(clip, x, y, Z_FX + 0.3, name=clip._name("badge"))
    clip.disc(0.24, RED, 0, 0, 0, g)
    clip.text(n, 0, 0, 0.25, BG, "center", "heavy", parent=g, z=0.05)
    return g.pop(t)


t1, t2, t3, t4, t5 = 1.0, 3.4, 5.9, 7.7, 10.4
clip.steps([
    (t1, "a change edits the page in memory and adds a log record", "1"),
    (t2, "at COMMIT the log buffer is flushed to the log file: fsync", "2"),
    (t3, "now the client gets its answer. The page is still dirty", ""),
    (t4, "later the page is written: its log record is already on disk", "3"),
    (t5, "commit waits for step 2, never for step 3", ""),
])

# 1
badge(t1 + 0.2, "1", M.cx, 0.35)
clip.arrow((M.cx, 0.05), (M.cx, -0.62), color=RED, width=0.05, head=0.17).draw(t1 + 0.35, 0.3)
clip.arrow((M.cx, 0.65), (M.cx, 0.93), color=RED, width=0.05, head=0.17).draw(t1 + 0.8, 0.25, sfx=None)
mem.set(t1 + 0.4, 2, "balance", 250, RED)
mem.flash(t1 + 0.4, 2, hold=1.2)
mem.dirty(t1 + 0.6)
rec = chip(buf.x - 1.57, LY, "id 2: balance 250", RED)
rec.pop(t1 + 1.0, sfx="row")

# 2
badge(t2 + 0.2, "2", 0.0, LY + 0.55)
a2 = clip.arrow((-0.7, LY), (0.7, LY), color=RED, width=0.06, head=0.2)
a2.draw(t2 + 0.3, 0.4)
fs = clip.text("fsync", 0.0, LY - 0.33, 0.22, RED, "center", "bold", z=Z_FX)
fs.show(t2 + 0.5)
clip.sfx(t2 + 0.8, "whoosh")
rec2 = chip(rec.x, LY, "id 2: balance 250", RED)
rec2.obj.location.z = Z_FX
rec2.show(t2 + 0.8, 0.01)
rec.fade(t2 + 0.8, 0.0, 0.05)
rec2.move(t2 + 0.8, x=fil.x - 2.45 + 0.82 * 3 + 0.9, dur=0.8, ease="inout")
rec2.edge.tint(t2 + 1.6, GREEN, 0.3)
a2.tint(t2 + 1.6, GREEN)
fs.tint(t2 + 1.6, GREEN)

# client answer
ans = clip.pill("COMMIT ✓  durable", fil.x + 2.93, LY - 0.85, 0.23, GREEN, BG, align="right")
ans.pop(t3 + 0.2, sfx="confirm")
mem.edge.tint(t3 + 0.9, WHITE, 0.2).tint(t3 + 1.2, RED, 0.3)
disk.rows[2]["cells"][2].tint(t3 + 0.9, AMBER, 0.3)

# 3
badge(t4 + 0.2, "3", 0.0, mem.cy + 0.55)
a3 = clip.arrow((-0.7, mem.cy), (0.7, mem.cy), color=GREEN, width=0.06, head=0.2)
rec2.txt.tint(t4 + 0.3, GREEN, 0.2).tint(t4 + 0.9, WHITE, 0.4)
a3.draw(t4 + 0.6, 0.4)
te = fly(clip, t4 + 1.0, (mem.cx, mem.cy), (disk.cx, disk.cy), mem.W, mem.H, dur=0.7)
disk.set(te, 2, "balance", 250, GREEN)
disk.flash(te, 2, GREEN, 0.07, hold=0.8)
mem.clean(te + 0.1)
mem.rows[2]["cells"][2].tint(te + 0.1, WHITE, 0.3)

clip.finish(hold=2.4)
