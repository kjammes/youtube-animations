"""04 · Chunks in a toast table: 200 kB of text is compressed to 66.7 kB, cut into
34 chunks of up to 1,996 bytes, four to a page, and the tuple keeps a pointer.

Article: "Chunks in a toast table" + the widget (34 chunks in 9 toast pages).
"""
from bigvalue import *

clip = Clip("04_toast_chunks", "chunks in a toast table", number=4)

heap = acct_table(clip, -7.0, 2.45, "heap page 0", "8 kB", "200 kB of text", size=0.26, row_h=0.46, notes_w=15, color2=RED)
heap.show(0.15)
toast = Table(clip, 1.25, 2.45, [("chunk_id", 9, "left"), ("chunk_seq", 9, "right"), ("chunk_data", 18, "left")], capacity=5,
              size=0.24, row_h=0.36, title="toast table", note="unique index on (chunk_id, chunk_seq)")

clip.steps([
    (0.5, "200 kB of text can't stay in the tuple"),
    (2.2, "first it is compressed: 66.7 kB"),
    (4.1, "then cut into chunks of up to 1,996 bytes: 34 of them"),
    (6.0, "each chunk is a row of the toast table, four to a page"),
    (8.7, "chunk_id says which value, chunk_seq says which part"),
    (10.6, "the tuple keeps a pointer of about 18 bytes"),
])

# the value: to scale with itself (14 units = 200 kB)
BY = -1.6
v = Block(clip, -7.0, BY, 0.4, 0.9, GREEN, "200 kB", 0.36)
v.show(0.8, 0.2)
v.resize(0.95, 14.0, None, 0.8)
clip.sfx(0.95, "whoosh")
CWID = 14.0 / 3
v.resize(2.5, CWID, None, 0.8)
v.move(2.5, x=-CWID / 2, dur=0.8)
v.relabel(2.9, "66.7 kB")
clip.sfx(2.5, "whoosh")

# 34 chunks
N = 34
v.hide(4.3, 0.1)
cw = CWID / 33.4
GAP = 0.1
chunks = []
for i in range(N):
    w = cw if i < N - 1 else cw * 0.4
    x = -CWID / 2 + i * cw
    c = clip.rect(1, 1, GREEN, x=x + 0.01, y=BY, z=Z_ROW + 0.2, anchor="left")
    c.obj.scale = (w - 0.02, 0.9, 1)
    c.fade(4.3, 0.62, 0.05)
    c.move(4.45, x=-(N * (cw + GAP)) / 2 + i * (cw + GAP), y=-0.65, dur=0.6, ease="inout")
    c.scale(4.45, w - 0.02, 0.6, "inout", sy=0.6)
    chunks.append(c)
for k in range(8):
    clip.sfx(4.45 + 0.07 * k, "tick")

# nine toast pages
PW, PG_, PH = 1.36, 0.22, 1.35
pages = [Card(clip, -7.0 + PW / 2 + i * (PW + PG_), -2.3, PW, PH, slots=4) for i in range(9)]
for i, p in enumerate(pages):
    p.show(6.0 + 0.05 * i, 0.25)
clip.sfx(6.0, "appear")
for i, c in enumerate(chunks):
    p = pages[i // 4]
    sx, sy = p.slot_xy(i % 4)
    t = 6.5 + 0.045 * i
    full = PW - 0.14
    c.move(t, x=sx, y=sy, dur=0.45, ease="inout")
    c.scale(t, full if i < N - 1 else full * 0.4, 0.45, "inout", sy=p.slot_h - 0.06)
    if i % 2 == 0:
        clip.sfx(t + 0.3, "tick")
cnt = clip.note(8.0, "9 pages", -7.0, -3.27, 0.26, WHITE, weight="bold")

# the rows of the toast table
toast.show(6.1)
ROWS = [(0, "1,996 B"), (1, "1,996 B"), (2, "1,996 B")]
for i, (seq, d) in enumerate(ROWS):
    toast.add(seq, [CHUNK_ID, seq, d], t=6.7 + 0.25 * i, flash=False)
toast.add("gap", ["…", "…", "30 more chunks"], t=7.6, color=MUTED, flash=False)
toast.add(33, [CHUNK_ID, 33, "799 B, the rest"], t=8.0, flash=False)
for k in (0, 1, 2, 33):
    toast.rows[k]["cells"][0].tint(8.9, BLUE, 0.3)
    toast.rows[k]["cells"][1].tint(9.5, RED, 0.3)
    toast.rows[k]["cells"][1].tint(10.5, WHITE, 0.4)
clip.sfx(8.9, "mark"); clip.sfx(9.5, "mark")

# the pointer
heap.set(10.7, 2, "notes", "→ chunk 41007", BLUE)
a = clip.arrow(heap.row_right(2, dx=0.05), toast.row_left(0, dx=-0.05), color=BLUE, width=0.05, head=0.18)
a.draw(11.0, 0.5)
clip.finish(hold=2.0)
