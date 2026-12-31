"""14 · Old versions and cleanup: VACUUM scans the heap, purge follows the undo log.

Article: "Old versions and cleanup" (widget case: clean up after two updates
and a delete: balance of id 2 to 250, its owner to 'mark grayson', id 3 deleted).
"""
from animkit import *
from sideview import *

clip = Clip("14_cleanup", "old versions and cleanup", number=14)
engines(clip, 0.2, y=3.35, sub_left="old versions in the heap", sub_right="old versions in the undo log")
rows = [
    (1, 750, 0, "(0,1)", 1, "atom eve", 100, "live"),
    (2, 750, 751, "(0,4)", 2, "invincible", 200, "dead"),
    (3, 750, 753, "(0,3)", 3, "omni-man", 300, "dead"),
    (4, 751, 752, "(0,5)", 2, "invincible", 250, "dead"),
    (5, 752, 0, "(0,5)", 2, "mark grayson", 250, "live"),
]
idx = {
    "pkey": [(("id", 1, 1), [1, "(0,1)"]), (("id", 2, 2), [2, "(0,2)"]), (("id", 2, 5), [2, "(0,5)"]), (("id", 3, 3), [3, "(0,3)"])],
    "owner": [(("owner", "atom eve", 1), ["atom eve", "(0,1)"]), (("owner", "invincible", 2), ["invincible", "(0,2)"]),
              (("owner", "mark grayson", 5), ["mark grayson", "(0,5)"]), (("owner", "omni-man", 3), ["omni-man", "(0,3)"])],
}
inno = [(1, 750, "-", "atom eve", 100, "live"), (2, 752, "U2", "mark grayson", 250, "live"),
        (3, 753, "U3", "omni-man", 300, "deleted")]
sec = [("atom eve", 1, "live"), ("invincible", 2, "deleted"), ("mark grayson", 2, "live"), ("omni-man", 3, "deleted")]
undo = [("U1", "id 2", "balance 200", 750, "-"), ("U2", "id 2", "owner invincible", 751, "U1"),
        ("U3", "id 3", "not deleted", 750, "-")]
C = dict(size=0.225, row_h=0.325, pad=0.15, vgap=0.6)
hv, iv = views(clip, y=2.68, pg=dict(rows=rows, index_rows=idx, capacity=5, **C),
               inno=dict(rows=inno, sec_rows=sec, undo_rows=undo, capacity=3, undo_capacity=3, **C))
H, P, S, U = hv.heap, iv.primary, iv.sec, iv.undo

t = 2.3
clip.steps([
    (0.6, "after two updates and a delete, both hold leftovers"),
    (t, "VACUUM scans the heap for tuples nobody can see any more"),
    (t + 2.2, "it removes them, and the index entries that point at them"),
    (t + 4.6, "purge reads the undo log, which lists what to remove"),
    (t + 6.9, "it removes the marked records, then the undo records"),
    (t + 8.8, "VACUUM searches the table for garbage. Purge has a list."),
])


def scanner(tab, keys, t0, dt):
    s = clip.rect(tab.W - 0.08, tab.row_h * 0.86, WHITE, x=tab.x0 + 0.04, y=tab.y0 + tab.slot_y(0), z=Z_FX, anchor="left", radius=0.05)
    s.fade(t0, 0.06, 0.15)
    for i, k in enumerate(keys):
        if i:
            s.move(t0 + dt * i, y=tab.y0 + tab.slot_y(i), dur=dt * 0.6, ease="inout")
        clip.sfx(t0 + dt * i, "tick")
    s.fade(t0 + dt * len(keys), 0.0, 0.2)


scanner(H, [1, 2, 3, 4, 5], t + 0.2, 0.36)
for i, lp in enumerate([1, 2, 3, 4, 5]):
    if lp in (2, 3, 4):
        H.flash(t + 0.35 + 0.36 * i, lp, AMBER, 0.09, hold=1.0)

u = t + 2.2
for n, lp in enumerate((2, 3, 4)):
    for j, col in enumerate(["xmin", "xmax", "t_ctid", "id", "owner", "balance"]):
        H.rows[lp]["cells"][H.col_index(col)].hide(u + 0.2 + 0.1 * n + 0.03 * j, 0.3)
clip.sfx(u + 0.2, "vanish")
for n, (tab, k) in enumerate(((hv.pkey, ("id", 2, 2)), (hv.pkey, ("id", 3, 3)), (hv.oidx, ("owner", "invincible", 2)),
                              (hv.oidx, ("owner", "omni-man", 3)))):
    tab.strike(u + 0.7 + 0.08 * n, k, AMBER)
hv.pkey.remove(u + 1.4, ("id", 3, 3))
hv.oidx.remove(u + 1.45, ("owner", "omni-man", 3))
hv.pkey.remove(u + 1.5, ("id", 2, 2))
hv.oidx.remove(u + 1.55, ("owner", "invincible", 2))
for n, lp in enumerate((2, 3, 4)):
    H.rows[lp]["cells"][0].tint(u + 1.8, DIM)
    hv.set_state(u + 1.8 + 0.08 * n, lp, "unused")

v = t + 4.6
scanner(U, ["U1", "U2", "U3"], v + 0.2, 0.6)
marks = [(U, "U2", S, ("invincible", 2), v + 0.9), (U, "U3", S, ("omni-man", 3), v + 1.5), (U, "U3", P, 3, v + 1.65)]
for _, _, tab, k, tt in marks:
    tab.flash(tt, k, AMBER, 0.09, hold=0.4 if tt > v + 1 else 1.0)

w = t + 6.9
for n, (tab, k) in enumerate(((P, 3), (S, ("invincible", 2)), (S, ("omni-man", 3)))):
    tab.strike(w + 0.1 + 0.1 * n, k, AMBER)
P.remove(w + 0.75, 3)
S.remove(w + 0.8, ("omni-man", 3))
S.remove(w + 0.85, ("invincible", 2))
for n, k in enumerate(("U3", "U2", "U1")):
    U.remove(w + 1.35 + 0.12 * n, k)
P.rows[2]["cells"][P.col_index("roll_ptr")].tint(w + 1.7, DIM, 0.3)

z = t + 8.8
p1 = clip.pill("scans the table", H.x0, H.y0 - H.H - 0.45, 0.22, PANEL_HI, WHITE, align="left")
p1.pop(z + 0.2)
clip.note(z + 0.45, "skipping all-visible pages", H.x0 + p1.w + 0.25, H.y0 - H.H - 0.45, 0.2, MUTED)
p2 = clip.pill("follows the undo log", S.x0 + S.W + 0.35, S.y0 - 0.55, 0.22, PANEL_HI, WHITE, align="left")
p2.pop(z + 0.7)
clip.finish(hold=2.0)
