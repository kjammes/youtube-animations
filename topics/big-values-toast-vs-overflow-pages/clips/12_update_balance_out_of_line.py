"""12 · An update that skips the big value, stored out of line: PostgreSQL copies the
pointer into a new tuple, InnoDB changes the row in place. No notes bytes move.

Article: "Updating" (PostgreSQL), "Updating, undo and purge", "Updating" table row 1.
"""
from bigvalue import *

clip = Clip("12_update_balance_out_of_line", "update the balance, value out of line", number=12)
sql = clip.sql(0.5, "UPDATE accounts SET balance = 250 WHERE id = 2;", y=3.2, prompt="sql>")
E2 = Engines2(clip)
E2.show(0.2)
c1 = counter(clip, L_X0 + 0.02, -2.85, "notes written", "0 B", 0.26, 0.5).show(0.8)
c2 = counter(clip, R_X0 + 0.02, -2.85, "notes written", "0 B", 0.26, 0.5).show(0.9)
a0 = E2.to_toast(0.95, 1, 0, bulge=1.0, dy=0.12)
b0 = E2.to_chain(1.1, 0)

t = sql.t_done + 0.2
clip.steps([
    (t, "PostgreSQL writes a whole new tuple, every column again"),
    (t + 2.1, "for notes that is only the pointer: the same chunks"),
    (t + 4.2, "InnoDB writes the old balance to undo, and nothing else"),
    (t + 6.2, "then it changes the balance in place"),
    (t + 8.2, "the 200 kB value is not touched in either engine"),
])
E2.heap.add(2, E2.tup(2, 250, "→ chunk 41007", "live"), t=t + 0.2, colors=[None, None, None, RED, BLUE, GREEN])
E2.tuple_old(t + 0.9, 1)
E2.heap.rows[2]["cells"][3].tint(t + 1.9, WHITE, 0.4)
p = clip.pill("pointer copied", 0, 0, 0.22, BLUE, BG)
p.obj.location.x, p.obj.location.y = E2.heap.x0 + 3.4, 0.2
p.pop(t + 2.2)
a1 = E2.to_toast(t + 2.5, 2, 0, bulge=0.55, dy=-0.12)
for c in E2.toast[0]:
    c.edge(t + 2.9, GREEN)

E2.undo.add("U1", ["U1", "id 2", "balance 200"], t=t + 4.4, colors=[BLUE, None, AMBER])
E2.prim.mark(t + 6.3, 2)
E2.prim.set(t + 6.4, 2, "balance", 250, RED, settle=1.4)
E2.prim.unmark(t + 7.9, 2)
for c in E2.chain[0].cards:
    c.edge(t + 6.9, GREEN)
c1.to(t + 8.3, "0 B", GREEN); c2.to(t + 8.45, "0 B", GREEN)
clip.sfx(t + 8.3, "confirm")
clip.finish(hold=2.2)
