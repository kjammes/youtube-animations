"""10 · Locking through a secondary index: InnoDB locks the idx_owner entry and
the PRIMARY record, PostgreSQL only the heap tuple.

Article: "Locking through a secondary index".
"""
from lockview import *

clip = Clip("10_secondary_index", "locking through a secondary index", number=10)
A = Strip(clip, "A", 3.3).show(0.15)
B = Strip(clip, "B", 2.7).show(0.25)
engines(clip, 0.3, y=2.05, size=0.36, bottom=-3.45)
k = dict(capacity=4, size=0.3, row_h=0.37, pad=0.13)
OWN = [("atom eve", 1), ("invincible", 2), ("omni-man", 3), ("robot", 6)]
LP = {1: 1, 2: 2, 3: 3, 6: 4}
BAL = {1: 100, 2: 200, 3: 300, 6: 600}
Y1, Y2 = 1.2, -1.35
LX, RX = -6.8, 0.85

# PostgreSQL
po = Table(clip, LX, Y1, [("owner", 12, "left"), ("TID", 5, "left")], title="accounts_owner_idx", **k)
pk = Table(clip, LX + po.W + 0.5, Y1, [("id", 6, "left"), ("TID", 5, "left")], title="accounts_pkey", **k)
hp = Table(clip, LX, Y2, [("xmax", 4, "right"), ("id", 2, "right"), ("owner", 12, "left"), ("balance", 7, "right")],
           title="heap", **k)
# InnoDB
io = Table(clip, RX, Y1, [("owner", 12, "left"), ("id", 2, "right")], title="idx_owner", **k)
ip = Table(clip, RX, Y2, [("id", 2, "right"), ("owner", 12, "left"), ("balance", 7, "right")], title="PRIMARY",
           note="the table", **k)
for o, i in OWN:
    po.add(i, [o, "(0,%d)" % LP[i]])
    pk.add(i, [i, "(0,%d)" % LP[i]])
    hp.add(i, [0, i, o, BAL[i]])
    io.add(i, [o, i])
    ip.add(i, [i, o, BAL[i]])
for j, T in enumerate((po, pk, hp, io, ip)):
    T.show(0.4 + 0.06 * j)

sa = A.run(0.8, "SELECT * FROM accounts WHERE owner = 'invincible' FOR UPDATE")
t = sa.t_done + 0.15
tb = t + 6.1
sb = B.run(tb, UPD_B)
r = sb.t_done + 0.1
clip.steps([
    (t, "PostgreSQL: only the tuple is locked, whatever index found it"),
    (t + 2.2, "InnoDB: first the index entry, with the gap before it"),
    (t + 4.0, "then the record in PRIMARY that the entry leads to"),
    (tb, "B comes through the primary key and never sees idx_owner"),
    (r + 0.1, "it still has to wait: the row itself is locked, in both"),
])


def side(T1, T2, t, bulge=-0.42):
    """The pointer from an entry to the row, down the left edge."""
    a = clip.arrow(T1.row_left(2, dx=-0.05), T2.row_left(2, dx=-0.05), (bulge, 0), (bulge, 0), color=BLUE, width=0.035)
    a.draw(t, 0.5)
    return a


def tag(T, who, mode, state, t, below=False, wait=None):
    x, y = T.row_right(2, dx=0.15)
    g = LockTag(clip, who, mode, x, y - (0.52 if below else 0.0), state, size=0.21, align="left")
    g.pop(t, wait_until=wait)
    return g


# PostgreSQL: one lock
po.flash(t + 0.2, 2, WHITE, 0.07, hold=1.0)
side(po, hp, t + 0.45)
hp.set(t + 1.0, 2, "xmax", 751, HELD)
hp.flash(t + 1.0, 2, HELD, 0.08, hold=None)
tag(hp, "A", "row lock", HELD, t + 1.1)
clip.note(t + 1.6, "no row locks in the indexes", LX + 1.5, Y2 + 0.33, 0.2, MUTED)

# InnoDB: two locks
io.flash(t + 2.4, 2, HELD, 0.08, hold=None)
gy = Y1 + (io.slot_y(0) + io.slot_y(1)) / 2
tag(io, "A", "X, next-key lock", HELD, t + 2.5)
gap = clip.rect(io.W - 0.06, 0.07, HELD, x=RX + 0.03, y=gy, z=Z_FX, anchor="left", radius=0.03)
gap.set_scale_now(0.01, 1.0)
gap.fade(t + 2.8, 1.0, 0.1)
gap.scale_x(t + 2.8, 1.0, 0.4)
clip.note(t + 3.0, "and this gap", RX + io.W + 0.15, gy + 0.16, 0.2, HELD)
side(io, ip, t + 4.1)
ip.flash(t + 4.5, 2, HELD, 0.08, hold=None)
tag(ip, "A", "X, record lock", HELD, t + 4.6)
sa.result(t + 4.9, "1 row, locked")

# B
end = r + 3.4
pk.flash(r, 2, WHITE, 0.07, hold=1.2)
sb.wait(r + 0.2, end)
tag(hp, "B", "waits for 751", WAIT, r + 0.5, below=True, wait=end)
tag(ip, "B", "X, record lock", WAIT, r + 0.7, below=True, wait=end)

clip.finish(end=end + 0.4)
