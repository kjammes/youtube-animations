"""15 · Cleaning up after the update: VACUUM frees the dead tuple and goes through the
toast table; purge frees the old chain with its undo record. A long transaction
holds both back.

Article: "Cleaning up" (both sections).
"""
from bigvalue import *

clip = Clip("15_cleanup", "VACUUM and purge", number=15)
E2 = Engines2(clip, values=2, heap_rows=[(1, 200, "→ chunk 41007", "old"), (2, 200, "→ chunk 41008", "live")],
              undo_rows=[("U1", "id 2", "notes → chain 1")], notes=("", "→ chain 2"))
for c in E2.toast[0] + E2.chain[0].cards:          # the old value is old from the start
    for p in c.parts:
        p.obj.color[:3] = lin(AMBER)
for l in (E2.tl[0], E2.cl[0]):
    l.obj.color[:3] = lin(AMBER)
E2.show(0.2, values=(0, 1))
a0 = E2.to_toast(0.8, 1, 0, color=AMBER, top=True)
u0 = E2.to_chain(0.9, 0, AMBER, undo="U1")

clip.steps([
    (0.5, "after the update, both engines still hold the old value"),
    (2.4, "a long transaction may still read it, so nothing can go"),
    (4.8, "it ends. VACUUM removes the dead tuple…"),
    (6.6, "…then goes through the toast table for the old chunks"),
    (8.8, "purge drops the undo record and frees the old chain"),
    (11.0, "both leave the space free for reuse"),
])

# the long transaction
tx = clip.box(5.4, 0.62, PANEL, WHITE, 0.03, x=0, y=3.2, radius=0.12)
tt = clip.text("long transaction, older snapshot: open", 0, 0, 0.24, WHITE, "center", "bold", z=0.1, parent=tx)
tx.pop(2.5)
v = clip.pill("VACUUM", -3.9, 2.45, 0.24, WHITE, BG); v.pop(3.1)
w = clip.pill("purge", 4.4, 2.45, 0.24, WHITE, BG); w.pop(3.2, sfx=None)
b1 = clip.pill("has to wait", -2.45, 2.45, 0.24, RED, BG); b1.pop(3.5, sfx="error")
b2 = clip.pill("has to wait", 5.75, 2.45, 0.24, RED, BG); b2.pop(3.6, sfx=None)
tx.kids[1].tint(4.8, LINE, 0.3)
tt.fade(4.8, 0.0, 0.2)
t2 = clip.text("the long transaction has ended", 0, 0, 0.24, MUTED, "center", "bold", z=0.1, parent=tx)
t2.fade(4.95, 1.0, 0.25)
b1.fade(4.9, 0.0, 0.2); b2.fade(4.9, 0.0, 0.2)
E2.heap.set(5.0, 1, "state", "dead", AMBER)


def sweep(cards, t, gap, scan=0.18):
    for i, c in enumerate(cards):
        c.edge(t + gap * i, RED, 0.06)
        clip.sfx(t + gap * i, "tick")
        for p in c.parts:
            p.fade(t + gap * i + scan, 0.0, 0.25)
        c.edge(t + gap * i + scan + 0.05, LINE, 0.3)


# VACUUM
E2.heap.mark(5.4, 1)
a0.fade(5.9, 0.0, 0.3)
E2.heap.remove(6.0, 1, close_gap=False)
sweep(E2.toast[0], 6.9, 0.14)
E2.tl[0].fade(8.2, 0.0, 0.2)
f1 = clip.text("9 toast pages, free for reuse", L_X0 + 0.02, E2.tl[0].cy, 0.22, GREEN); f1.show(8.4)
clip.sfx(8.4, "confirm")
# purge
E2.undo.mark(9.0, "U1")
u0.fade(9.35, 0.0, 0.3)
E2.undo.remove(9.4, "U1")
sweep(E2.chain[0].cards, 9.7, 0.08)
for l in E2.chain[0].links:
    l.fade(10.2, 0.0, 0.4)
for c in E2.chain[0].cards:
    c.inside.tint(10.6, DIM, 0.3)
E2.cl[0].fade(10.8, 0.0, 0.2)
f2 = clip.text("13 overflow pages, free for reuse", R_X0 + 0.02, E2.cl[0].cy, 0.22, GREEN); f2.show(11.0)
clip.sfx(11.0, "confirm")
clip.finish(hold=2.0, end=13.3)
