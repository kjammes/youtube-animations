"""17 · A prefix index never covers: it finds the row, but the query still goes to
PRIMARY and through the chain, because the index has only 100 characters.

Article: "Indexes and big values", last part.
"""
from bigvalue import *

clip = Clip("17_prefix_never_covers", "a prefix index never covers", number=17)
sql = clip.sql(0.4, "SELECT notes FROM accounts WHERE notes LIKE 'invincible%';", prompt="mysql>", y=3.2, type_cps=42)
IY = 1.85
ix = Table(clip, -7.2, IY, [("notes(100)", 26, "left"), ("id", 2, "right")], capacity=3, size=0.26, row_h=0.46, title="idx_notes",
           note="prefix index")
for i, s in ((1, "atom eve … 100 characters"), (2, "invincible … 100 characters"), (3, "omni-man … all 90")):
    ix.add(i, [s, i])
pr = acct_table(clip, 2.2, IY, "PRIMARY", "leaf page", "→ page 1", size=0.26, row_h=0.46, notes_w=15)
ix.show(0.2); pr.show(0.3)
CY = -1.95
ch = Chain(clip, -7.0, CY, 13, 0.86, 1.0, 0.235, last=0.5, size=0.26, rtl=True)
ch.show(0.5, 0.03)
clip.text("overflow pages: the whole value, 200 kB", -7.0, CY + 0.82, 0.25, WHITE, weight="bold").rise(0.6)

t = sql.t_done + 0.2
clip.steps([
    (t, "the prefix index finds the row for the search"),
    (t + 2.0, "but it holds only the first 100 characters of notes"),
    (t + 4.2, "so the query goes to PRIMARY with the id…"),
    (t + 6.0, "…and reads the chain, page by page, for the value"),
    (t + 8.4, "a prefix index can't cover a query that selects notes"),
])
ix.mark(t + 0.3, 2)
ix.tint_row(t + 0.5, 2, GREEN, cols=["notes(100)"])
no = clip.pill("100 characters, not the whole value", ix.x0 + ix.W / 2, IY - ix.H - 0.35, 0.24, RED, BG)
no.pop(t + 2.2, sfx="error")
ix.rows[2]["cells"][1].tint(t + 4.2, BLUE, 0.2)
a = clip.arrow(ix.row_right(2, dx=0.05), pr.row_left(2, dx=-0.05), color=BLUE, width=0.05, head=0.18)
a.draw(t + 4.4, 0.5)
pr.mark(t + 4.8, 2)
c0 = ch.cards[0]
b = clip.arrow((c0.x, IY - pr.H - 0.05), (c0.x, CY + 0.54), color=BLUE, width=0.05, head=0.18)
b.draw(t + 6.1, 0.4)
for i, c in enumerate(ch.cards):
    c.read(t + 6.6 + 0.12 * i, 0.2, after=GREEN)
clip.finish(end=t + 8.4 + 2.4)
