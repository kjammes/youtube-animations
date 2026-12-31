"""14 · An update that changes the big value: new chunks under a new chunk_id against a
new chain. The old ones stay, for readers with an older snapshot.

Article: "Updating", "Updating, undo and purge", "Updating" table row 3 (the model writes 11 and 15 pages).
"""
from bigvalue import *

clip = Clip("14_update_notes", "update the big value itself", number=14)
sql = clip.sql(0.4, "UPDATE accounts SET notes = '…' WHERE id = 2;", y=3.2, prompt="sql>", type_cps=42)
E2 = Engines2(clip, values=2)
E2.show(0.2)
c1 = counter(clip, L_X0 + 0.02, -3.33, "pages written", "0", 0.24, 0.42).show(0.8)
c2 = counter(clip, R_X0 + 0.02, -3.33, "pages written", "0", 0.24, 0.42).show(0.9)
a0 = E2.to_toast(0.95, 1, 0, top=True)
b0 = E2.to_chain(1.1, 0)

t = sql.t_done + 0.2
clip.steps([
    (t, "PostgreSQL first writes the value again, under a new chunk_id"),
    (t + 2.1, "then a new tuple that points at it"),
    (t + 4.1, "InnoDB writes a new chain of 13 pages, uncompressed"),
    (t + 6.2, "undo keeps the pointer to the old chain, not a copy of it"),
    (t + 8.4, "the old values stay: an older snapshot may still need them"),
])
# PostgreSQL: chunks, toast index, tuple
E2.show_toast(t + 0.3, 1, 0.12, sfx="tick")
for i in range(1, 10):
    c1.to(t + 0.3 + 0.12 * (i - 1), i, dur=0.08, sfx=None)
c1.to(t + 1.5, 10, dur=0.15, sfx=None)
E2.heap.add(2, E2.tup(2, 200, "→ chunk 41008", "live"), t=t + 2.3, colors=[None] * 4 + [RED, GREEN])
c1.to(t + 2.4, 11, RED)
E2.tuple_old(t + 2.9, 1)
E2.paint_toast(t + 3.0, 0, AMBER)
E2.tl[0].tint(t + 3.0, AMBER)
E2.heap.rows[2]["cells"][4].tint(t + 3.6, BLUE, 0.3)
a1 = E2.to_toast(t + 3.1, 2, 1, bulge=0.9)
a0.tint(t + 3.0, AMBER)

# InnoDB: chain, undo, record
E2.show_chain(t + 4.3, 1, 0.09, sfx="tick")
for i in range(1, 14):
    c2.to(t + 4.3 + 0.09 * (i - 1), i, dur=0.06, sfx=None)
E2.undo.add("U1", ["U1", "id 2", "notes → chain 1"], t=t + 6.4, colors=[BLUE, None, AMBER])
c2.to(t + 6.5, 14, dur=0.2, sfx=None)
b0.unwind(t + 6.2, 0.3)      # fade() would leave it in front of the next arrow
u = E2.to_chain(t + 6.7, 0, AMBER, undo="U1")
E2.prim.mark(t + 7.3, 2)
E2.prim.set(t + 7.4, 2, "notes", "→ chain 2", RED).tint(t + 8.2, BLUE, 0.3)
c2.to(t + 7.5, 15, RED)
E2.prim.unmark(t + 8.4, 2)
b1 = E2.to_chain(t + 7.7, 1)
E2.chain[0].paint(t + 7.6, AMBER)
E2.cl[0].tint(t + 7.6, AMBER)
clip.finish(end=t + 8.4 + 2.3)
