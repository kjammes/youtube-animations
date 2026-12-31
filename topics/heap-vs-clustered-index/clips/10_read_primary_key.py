"""10 · Read one row by primary key, after the row was updated twice.

Article: "Reading by primary key" (widget case: find id 2 after 2 updates:
balance to 250, then owner to 'mark grayson'). accounts_pkey holds two
entries for id 2 and the heap is asked about each.
"""
from animkit import *
from sideview import *

clip = Clip("10_read_primary_key", "reading by primary key", number=10)
engines(clip, 0.2, y=2.5)
rows = [
    (1, 750, 0, "(0,1)", 1, "atom eve", 100, "live"),
    (2, 750, 751, "(0,4)", 2, "invincible", 200, "dead"),
    (3, 750, 0, "(0,3)", 3, "omni-man", 300, "live"),
    (4, 751, 752, "(0,5)", 2, "invincible", 250, "dead"),
    (5, 752, 0, "(0,5)", 2, "mark grayson", 250, "live"),
]
idx = {"pkey": [(("id", 1, 1), [1, "(0,1)"]), (("id", 2, 2), [2, "(0,2)"]), (("id", 2, 5), [2, "(0,5)"]),
                (("id", 3, 3), [3, "(0,3)"])]}
inno = [(1, 750, "-", "atom eve", 100, "live"), (2, 752, "U2", "mark grayson", 250, "live"),
        (3, 750, "-", "omni-man", 300, "live")]
C = dict(size=0.235, row_h=0.36, pad=0.13)
hv, iv = views(clip, y=1.85, dx=0.62,
               pg=dict(rows=rows, index_rows=idx, owner_idx=False, capacity=5, **C),
               inno=dict(rows=inno, sec=False, undo=False, capacity=3, cols=["id", "trx_id", "owner", "balance", "state"],
                         size=0.26, row_h=0.46, pad=0.24))
tp = Tally(clip, PGX, [("index search", "0×"), ("heap visit", "0×")], digits=2).show(0.7)
ti = Tally(clip, INX, [("index search", "0×"), ("heap visit", "0×")], digits=2).show(0.8)
sql = clip.sql(0.4, "SELECT * FROM accounts WHERE id = 2;", prompt="sql>")
t = sql.t_done + 0.2
H, K, P = hv.heap, hv.pkey, iv.primary

clip.steps([
    (0.7, "id 2 was updated twice: balance, then owner"),
    (t, "PostgreSQL searches accounts_pkey: two entries for id 2"),
    (t + 1.9, "first entry: (0,2) is dead, and so is (0,4) behind it"),
    (t + 4.4, "second entry: (0,5) is the live version"),
    (t + 6.4, "InnoDB searches the clustered index. The row is in the leaf."),
    (t + 8.6, "one row: the difference is the trip to the heap"),
])
a, b = ("id", 2, 2), ("id", 2, 5)
K.mark(t + 0.2, a)
K.mark(t + 0.4, b)
tp.set(t + 0.5, 0, "1×", RED, 1.0)

u = t + 1.9
a1 = side_pointer(clip, u + 0.1, K, a, H, 2)
H.flash(u + 0.6, 2, AMBER, 0.09, hold=0.9)
tp.set(u + 0.6, 1, "1×", RED, 1.0)
ch = hv.chain(u + 1.1, 2, 4, color=AMBER, bulge=0.45)
H.flash(u + 1.6, 4, AMBER, 0.09, hold=0.4)
clip.sfx(u + 1.6, "tick")

v = t + 4.4
a1.fade(v - 0.1, 0.0, 0.2)
ch.fade(v - 0.1, 0.0, 0.2)
K.unmark(v, a)
a2 = side_pointer(clip, v + 0.2, K, b, H, 5, color=GREEN)
H.flash(v + 0.75, 5, GREEN, 0.07, hold=None)
clip.sfx(v + 0.75, "confirm")
tp.set(v + 0.7, 1, "2×", RED)

w = t + 6.4
root = clip.pill("search PRIMARY for 2", P.x0, -0.95, 0.2, BLUE, BG, align="left")
root.pop(w + 0.1)
ar = clip.arrow((P.x0 - 0.02, -0.95), P.row_left(2, dx=-0.04), (-0.55, 0.0), (-0.55, 0.0), color=GREEN)
ar.draw(w + 0.4, 0.5)
ti.set(w + 0.5, 0, "1×", RED, 1.0)
P.flash(w + 0.9, 2, GREEN, 0.07, hold=None)
clip.sfx(w + 0.9, "confirm")
clip.note(w + 1.2, "no second structure to visit", P.x0, -1.5, 0.22, WHITE)
z = t + 8.6
ti.nums[1].tint(z + 0.3, GREEN, 0.3)
clip.sfx(z + 0.3, "mark")
clip.finish(hold=2.2)
