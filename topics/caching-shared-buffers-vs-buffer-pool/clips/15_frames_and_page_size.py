"""15 · The default 128 MB is 16,384 frames of 8 kB or 8,192 frames of 16 kB, and a lone hot row holds a whole one.

Article: "Where each page can be" (table) and "What competes for the frames" (page size). One tile stands for 128 frames.
"""
from cacheview import *

clip = Clip("15_frames_and_page_size", "128 MB of frames", number=15)
engines(clip, 0.15, y=3.35, sub_left="shared_buffers = 128 MB", sub_right="innodb_buffer_pool_size = 128 MB")
BW, BH, BY = 6.4, 3.2, 1.05
halves = [(L_CX, 16, 8, 128), (R_CX, 8, 8, 128)]
T0, T1 = 1.2, 4.0
for (cx, cols, rows, per) in halves:
    fr = clip.box(BW + 0.2, BH + 0.2, None, LINE, x=cx, y=BY, z=Z_PANEL)
    fr.show(0.4)
    cw, ch = BW / cols, BH / rows
    n = cols * rows
    for i in range(n):
        r, c = divmod(i, cols)
        q = clip.rect(cw - 0.06, ch - 0.06, MUTED, x=cx - BW / 2 + cw * (c + 0.5), y=BY + BH / 2 - ch * (r + 0.5),
                      z=Z_ROW, radius=0.03)
        q.fade(T0 + (T1 - T0) * i / n, 0.32, 0.15)
clip.sfx(0.4, "appear")
for k in range(16):
    clip.sfx(T0 + (T1 - T0) * k / 16, "tick")

CY = -1.05
for cx, total, size in ((L_CX, 16384, "8 kB"), (R_CX, 8192, "16 kB")):
    txt = clip.text("0", cx - 0.12, CY, 0.4, WHITE, "right", "heavy", z=Z_FX)
    txt.show(0.9)
    tag(clip, 0.9, "frames of " + size, cx + 0.1, CY, MUTED, 0.24)
    for k in range(1, 9):
        txt = txt.swap(T0 + (T1 - T0) * k / 8 - 0.3, "{:,}".format(total * k // 8), WHITE, dur=0.25, sfx=None)
for cx in (L_CX, R_CX):
    tag(clip, 1.4, "1 tile = 128 frames", cx, -1.55, MUTED, 0.19, "center")

# one frame of each, with one hot row on it
t = 5.6
H, W8 = 1.05, 1.5
FY = -2.7
boxes = []
for cx, w, rows, lab in ((L_CX, W8, 4, "8 kB"), (R_CX, 2 * W8, 4, "16 kB")):
    f = clip.box(w, H, PANEL, WHITE, x=cx, y=FY, z=Z_ROW, name="one frame")
    f.pop(t + 0.1)
    half = w / W8
    lines = []
    for col in range(int(half)):
        for r in range(rows):
            b = clip.bar(W8 - 0.36, 0.09, DIM, x=cx - w / 2 + 0.18 + col * W8, y=FY + H / 2 - 0.2 - r * 0.215, z=Z_TEXT)
            b.fade(t + 0.4 + 0.03 * r, 1.0, 0.2)
            lines.append(b)
    tag(clip, t + 0.3, "one frame", cx - w / 2 - 0.2, FY + 0.16, WHITE, 0.21, "right", "bold")
    tag(clip, t + 0.35, lab, cx - w / 2 - 0.2, FY - 0.2, MUTED, 0.21, "right")
    boxes.append((f, lines, cx, w))
t = 7.7
for f, lines, cx, w in boxes:
    lines[1].tint(t + 0.2, GREEN, 0.25)
    tag(clip, t + 0.3, "1 hot row", cx + w / 2 + 0.2, FY + 0.16, GREEN, 0.21, weight="bold")
clip.sfx(t + 0.2, "mark")
t = 9.7
for f, lines, cx, w in boxes:
    f.kids[1].tint(t + 0.2, RED, 0.25)
    tag(clip, t + 0.3, "%d kB held" % (8 if w < 2 else 16), cx + w / 2 + 0.2, FY - 0.2, RED, 0.21, weight="bold")
clip.sfx(t + 0.2, "mark")

clip.steps([
    (0.4, "both set aside 128 MB for pages by default"),
    (2.0, "the same memory: half as many frames, each twice as big"),
    (5.6, "a page is cached whole, whatever part of it is needed"),
    (7.7, "say only one row on it is hot"),
    (9.7, "it still occupies a whole frame, twice as large in InnoDB"),
])
clip.finish(hold=2.4)
