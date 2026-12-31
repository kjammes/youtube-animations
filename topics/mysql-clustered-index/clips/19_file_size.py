"""19 · Deleting 90% of the rows doesn't shrink the file: 21 MB stays 21 MB.
OPTIMIZE TABLE rebuilds it: 8 MB.

Article: warning "Deleting rows does not shrink the file".
"""
from cindex import *

clip = Clip("19_file_size", "the file doesn't shrink", number=19)
MB = 13.4 / 21                       # units per MB: both files are drawn to scale
X0, Y1, Y2, H = -6.7, 1.2, -1.75, 1.7
top = Group(clip, 0.0, -1.0, 0.0, name="old file")            # centred until the new file needs the room
f1 = clip.box(21 * MB, H, PANEL, MUTED, 0.03, x=0, y=Y1, radius=0.08, parent=top)
f1.show(0.2)
clip.text("accounts", X0, Y1 + H / 2 + 0.4, 0.3, WHITE, weight="bold", parent=top).rise(0.3)
sub = clip.text("200,000 rows", X0 + 9 * clip.ADV * 0.3, Y1 + H / 2 + 0.4, 0.23, MUTED, parent=top); sub.rise(0.35)
sz = clip.text("21 MB", -X0, Y1 + H / 2 + 0.45, 0.5, WHITE, "right", "heavy", parent=top); sz.rise(0.4)

# 200 marks of 1,000 rows each
NC, NR = 40, 5
px, py = (21 * MB - 0.3) / NC, (H - 0.24) / NR
rnd = random.Random(4)
keep = sorted(rnd.sample(range(NC * NR), 20))
marks = []
for i in range(NC * NR):
    c, r = i // NR, i % NR
    m = clip.rect(px * 0.72, py * 0.62, GREEN, x=X0 + 0.15 + px * (c + 0.5), y=Y1 + H / 2 - 0.12 - py * (r + 0.5), z=Z_TEXT, radius=0.03, parent=top)
    m.fade(0.5 + 0.018 * c, 0.85, 0.2)
    marks.append(m)
clip.note(1.3, "1 mark = 1,000 rows", X0, Y1 - H / 2 - 0.3, 0.2, MUTED, parent=top)

clip.steps([
    (0.4, "a table with 200,000 rows takes 21 MB"),
    (2.6, "delete 90% of them, and let purge clean up"),
    (5.3, "the space is free for this table, but the file stays"),
    (7.6, "OPTIMIZE TABLE rebuilds the table into a new file"),
])
clip.sfx(2.8, "whoosh")
for i, m in enumerate(marks):
    if i not in keep:
        c = i // NR
        m.tint(2.8 + 0.02 * c, AMBER, 0.25)
        m.fade(4.0 + 0.022 * c, 0.0, 0.3)
clip.sfx(4.0, "vanish")
sub = sub.swap(3.4, "20,000 rows", MUTED)
st = clip.pill("still 21 MB", -X0, Y1 - H / 2 - 0.36, 0.26, AMBER, BG, align="right", parent=top); st.pop(5.5, sfx="error")

top.move(6.9, y=0.0, dur=0.6, ease="inout")
clip.sfx(6.9, "whoosh")
q = sql(clip, 7.3, "OPTIMIZE TABLE accounts;", y=3.15, x=-1.9)
t = q.t_done + 0.4
f2 = clip.box(8 * MB, H, PANEL, GREEN, 0.03, x=X0 + 4 * MB, y=Y2, radius=0.08)
f2.show(t)
clip.text("new file", X0, Y2 + H / 2 + 0.27, 0.24, WHITE, weight="bold").rise(t)
clip.sfx(t + 0.4, "whoosh")
for j, i in enumerate(keep):
    c, r = j // 2, j % 2
    marks[i].move(t + 0.4 + 0.03 * j, x=X0 + 8 * MB * (c + 0.5) / 10, y=Y2 + 0.36 - 0.72 * r, dur=0.7, ease="inout")
f1.fade(t + 1.6, 0.25, 0.4)
st.hide(t + 1.5)
sz.fade(t + 1.6, 0.25, 0.4)
clip.text("8 MB", X0 + 8 * MB + 0.4, Y2 + 0.18, 0.72, GREEN, "left", "heavy").pop(t + 1.7, sfx="confirm")
clip.note(t + 2.1, "reads and writes carry on for most of the rebuild", X0 + 8 * MB + 0.42, Y2 - 0.45, 0.22, MUTED)
clip.finish(hold=2.0)
