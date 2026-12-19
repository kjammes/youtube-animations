"""01 · Example clip: replace with one idea from the article.

Article: "<section heading this clip illustrates>".
Delete this file once the topic has real clips.
"""
from animkit import *

clip = Clip("01_example", "one idea per clip", number=1)

# 1. the command that starts the story (types out, then t_done is when it ends)
sql = clip.sql(0.4, "SELECT * FROM accounts WHERE id = 2;")
t = sql.t_done + 0.25

# 2. numbered captions at the bottom pace the narration (one every 1.5-2.5 s)
clip.steps([
    (t, "a table appears"),
    (t + 2.0, "the row that matters lights up"),
    (t + 4.0, "the outcome, in one short line"),
])

# 3. the picture
tb = Table(clip, -3.0, 1.6, [("id", 3, "right"), ("owner", 10, "left"), ("balance", 7, "right")],
           capacity=4, size=0.24, row_h=0.42, title="accounts", note="")
for k, owner, bal in [(1, "atom eve", 100), (2, "invincible", 200), (3, "omni-man", 300)]:
    tb.add(k, [k, owner, bal])
tb.show(t + 0.1)
tb.mark(t + 2.0, 2, RED)
ok = clip.pill("✓ found", tb.row_right(2, dx=0.4)[0], tb.row_right(2)[1], 0.2, GREEN, BG, align="left")
ok.pop(t + 4.0, sfx="confirm")

clip.finish(hold=2.0)
