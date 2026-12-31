"""03 · The loop in code, one line at a time, next to the array it works on.

Article (binary search): the Java method in "How each step works". Target 49.
"""
from animkit import *
from treeview import *

clip = Clip("03_the_code", "the loop in code", number=3)
av = ArrayView(clip, y=2.1)
av.show(0.15, gap=0.02)
bar, ys = code(clip, 0.5, [
    "int lo = 0, hi = values.length - 1;",
    "while (lo <= hi) {",
    "    int mid = (lo + hi) >>> 1;",
    "    if (values[mid] == target) return mid;",
    "    if (values[mid] < target) lo = mid + 1;",
    "    else hi = mid - 1;",
    "}",
    "return -1;",
], x=-7.0, y=0.55, size=0.27, lh=0.42)
clip.steps([
    (0.5, "target = 49"),
    (1.7, "start with the whole array: lo = 0, hi = 14"),
    (3.0, "mid = 7: 41 is smaller, so lo = 8"),
    (5.6, "mid = 11: 53 is larger, so hi = 10"),
    (8.2, "mid = 9: 49 equals the target"),
    (9.8, "return 9: found after 3 comparisons"),
])
# the variables, live
vx = 3.1
labs = {}
for k, (n, y, v) in enumerate([("target", -0.1, "49"), ("lo", -0.75, "0"), ("hi", -1.4, "14"), ("mid", -2.05, "–")]):
    clip.text(n, vx, y, 0.32, MUTED, "right", "medium").show(1.2 + 0.08 * k)
    labs[n] = clip.text(v, vx + 0.35, y, 0.4, RED if n == "target" else WHITE, "left", "heavy")
    labs[n].show(1.2 + 0.08 * k)

def line(t, i):
    bar.move(t, y=ys[i], dur=0.15, ease="inout")
    clip.sfx(t, "tick", 0.6)

bar.fade(1.7, 0.10, 0.2)
av.marker(1.9, "lo", 0)
av.marker(2.1, "hi", 14)
def turn(t, mid, last=None, who=None, to=None, drop=None):
    line(t, 1)
    line(t + 0.3, 2)
    av.marker(t + 0.35, "mid", mid, RED, row=1, dur=0.35)
    labs["mid"] = labs["mid"].swap(t + 0.4, str(mid), RED)
    av.look(t + 0.7, mid)
    line(t + 0.8, 3)
    if last:
        return
    line(t + 1.2, 4)
    if who == "hi":
        line(t + 1.5, 5)
    u = t + (1.7 if who == "hi" else 1.45)
    labs[who] = labs[who].swap(u, str(to), RED)
    av.marker(u, who, to, dur=0.35)
    av.drop(u, *drop, gap=0.02)

turn(3.0, 7, who="lo", to=8, drop=(0, 7))
turn(5.6, 11, who="hi", to=10, drop=(11, 14))
turn(8.2, 9, last=True)
av.found(9.5, 9)
bar.tint(9.5, GREEN, 0.2)
clip.finish(hold=2.4)
