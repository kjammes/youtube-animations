"""02 · When lo passes hi, the value is not there.

Article (binary search): "How each step works" ("When lo passes hi ...").
"""
from animkit import *
from treeview import *

clip = Clip("02_not_in_the_array", "a value that isn't there", number=2)
av = ArrayView(clip, y=0.45)
av.show(0.2)
tg = clip.text("find 50", 0, 2.5, 0.5, RED, "center", "heavy")
tg.pop(0.7)
cnt = Counter(clip, 0.9, "comparisons", y=2.5)
clip.steps([
    (0.6, "same array, but 50 is not in it"),
    (2.0, "41 is smaller: lo moves past it"),
    (3.5, "53 is larger: hi moves before it"),
    (4.9, "49 is smaller: lo moves again"),
    (6.2, "one value is left, and 51 is larger: hi moves before it"),
    (8.0, "lo has passed hi: nothing is left to look at"),
    (9.6, "4 comparisons to be sure it isn't there"),
])
av.marker(1.2, "lo", 0)
av.marker(1.35, "hi", 14)
for k, (t, mid, drop, who, to) in enumerate([(2.2, 7, (0, 7), "lo", 8), (3.6, 11, (11, 14), "hi", 10),
                                             (5.0, 9, (8, 9), "lo", 10), (6.4, 10, (10, 10), "hi", 9)]):
    av.marker(t, "mid", mid, RED, row=1)
    av.look(t + 0.35, mid)
    cnt.set(t + 0.35, k + 1)
    av.drop(t + 0.75, *drop)
    av.marker(t + 0.85 if k < 3 else 7.6, who, to, WHITE)
av.marks["mid"].fade(7.6, 0.0, 0.3)
av.marks["lo"].tint(8.2, RED, 0.2)
av.marks["hi"].tint(8.2, RED, 0.2)
p = clip.pill("lo > hi", 0, -1.35, 0.36, RED, BG)
p.pop(8.3, sfx="error")
r = clip.text("return -1", 0, -2.2, 0.3, WHITE, "center", "bold")
r.rise(9.2, sfx="note")
clip.finish(hold=2.2)
