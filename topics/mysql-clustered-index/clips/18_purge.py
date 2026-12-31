"""18 · Purge: the background threads work through the history list and go
straight to the delete-marked records. Secondary index first, then the row.

Article: "Purge: cleaning up old versions".
"""
from cindex import *

clip = Clip("18_purge", "purge", number=18)
rows = [(1, 750, "-", "atom eve", 100, "live"), (2, 752, "U2", "mark grayson", 250, "live"), (3, 753, "U3", "omni-man", 300, "deleted")]
secs = [("atom eve", 1), ("invincible", 2, "deleted"), ("mark grayson", 2), ("omni-man", 3, "deleted")]
undo = [("U1", "id 2", "balance 200", 750, "-"), ("U2", "id 2", "owner invincible", 751, "U1"), ("U3", "id 3", "not deleted", 750, "-")]
iv = inno(clip, rows=rows, sec_rows=secs, undo_rows=undo, capacity=3, sec_capacity=4, undo_capacity=3, y=2.35, vgap=1.0)
P, U, S = iv.primary, iv.undo, iv.sec
for i in (2, 3):
    P.rows[i]["cells"][2].tint(0.0, BLUE, 0.0)
U.rows["U2"]["cells"][4].tint(0.0, BLUE, 0.0)
iv.show(0.15)
hl = clip.text("history list length", S.x0 + 0.02, -1.0, 0.25, MUTED, weight="medium"); hl.rise(0.6)
n = clip.text("3", S.x0 + 0.02, -1.6, 0.72, WHITE, "left", "heavy"); n.rise(0.65)
clip.steps([
    (0.5, "two updates and a delete left old versions behind"),
    (2.3, "purge reads the undo logs, from the oldest"),
    (4.4, "they say what changed: no table scan"),
    (6.2, "delete-marked entries go first, from the secondary index"),
    (8.2, "then the delete-marked row, from the clustered index"),
    (9.9, "and then the undo records themselves"),
])
t = 2.4
scan = clip.rect(U.W - 0.08, U.row_h * 0.86, WHITE, x=U.x0 + 0.04, y=U.y0 + U.slot_y(0), z=Z_FX, anchor="left", radius=0.05)
scan.fade(t, 0.07, 0.2)
for i in range(3):
    if i:
        scan.move(t + 0.5 * i, y=U.y0 + U.slot_y(i), dur=0.25, ease="inout")
    clip.sfx(t + 0.5 * i, "tick")
scan.fade(t + 1.6, 0.0, 0.3)
t = 4.4
k1, k2 = ("invincible", 2), ("omni-man", 3)
a1 = clip.arrow(U.row_left("U2", dx=-0.05), S.row_right(k1, dx=0.05), (-0.45, 0), (0.45, 0), color=BLUE)
a2 = clip.arrow(U.row_right("U3", dx=0.05), P.row_right(3, dx=0.05), (0.8, 0), (0.8, 0), color=BLUE)
U.flash(t + 0.1, "U2", RED, 0.09, hold=0.7); a1.draw(t + 0.3, 0.45); S.mark(t + 0.75, k1, AMBER, 0.09)
U.flash(t + 0.6, "U3", RED, 0.09, hold=0.7); a2.draw(t + 0.8, 0.5); P.mark(t + 1.25, 3, AMBER, 0.09); S.mark(t + 1.3, k2, AMBER, 0.09)
t = 6.2
a1.unwind(t)
S.strike(t + 0.1, k1, AMBER); S.strike(t + 0.25, k2, AMBER)
S.remove(t + 0.8, k1); S.remove(t + 1.4, k2)
t = 8.2
a2.unwind(t)
P.strike(t + 0.1, 3, AMBER); P.remove(t + 0.7, 3)
t = 9.9
for i, u in enumerate(("U1", "U2", "U3")):
    U.remove(t + 0.15 + 0.45 * i, u, dur=0.25, close_gap=False)
    n = n.swap(t + 0.2 + 0.45 * i, str(2 - i), GREEN if i == 2 else WHITE, dur=0.3)
P.rows[2]["cells"][2].tint(t + 1.3, DIM, 0.3)
clip.pill("the updates left nothing in the table", U.x0 + 0.02, U.y0 - U.H - 0.42, 0.25, GREEN, BG, align="left").pop(t + 1.7, sfx="confirm")
clip.finish(hold=2.0)
