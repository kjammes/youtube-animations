"""01 · Binary search: look at the middle, throw away half, repeat.

Article (binary search): "The idea" and "How each step works". The array is
the widget's; searching 51 takes the maximum of 4 comparisons.
"""
from animkit import *
from treeview import *

clip = Clip("01_binary_search", "binary search: halve, repeat", number=1)
av = ArrayView(clip, y=0.45)
av.show(0.2)
tg = clip.text("find 51", 0, 2.5, 0.5, RED, "center", "heavy")
tg.pop(0.9)
left = Counter(clip, 1.0, "comparisons", y=2.5)

clip.steps([
    (0.6, "a sorted array: 15 values"),
    (1.9, "lo and hi mark the part that can still hold the target"),
    (3.2, "look at the middle: 41 is smaller, drop it and all to its left"),
    (5.4, "53 is larger, so drop it and everything to its right"),
    (7.4, "49 is smaller: one value is left"),
    (9.0, "found: 15 values, at most 4 comparisons"),
])
av.marker(2.0, "lo", 0, WHITE)
av.marker(2.2, "hi", 14, WHITE)

verdict = None
def compare(t, n, i, text, color):
    global verdict
    av.marker(t, "mid", i, RED, row=1)
    av.look(t + 0.35, i)
    left.set(t + 0.35, n)
    if verdict:
        verdict.fade(t, 0.0, 0.2)
    verdict = clip.note(t + 0.45, text, 0, -1.95, 0.36, color, "center", "bold", sfx=None)

compare(3.3, 1, 7, "41 < 51", WHITE)
av.drop(4.3, 0, 7)
av.marker(4.5, "lo", 8)
compare(5.5, 2, 11, "53 > 51", WHITE)
av.drop(6.4, 11, 14)
av.marker(6.5, "hi", 10)
compare(7.3, 3, 9, "49 < 51", WHITE)
av.drop(8.1, 8, 9)
av.marker(8.2, "lo", 10)
compare(8.9, 4, 10, "51 = 51", GREEN)
av.found(9.5, 10)
clip.finish(hold=2.2)
