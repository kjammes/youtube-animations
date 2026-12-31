"""Layout check + contact sheet for a built clip, for review.
   blender -b build/<topic>/<clip>.blend --python common/check.py -- [--every 0.25] [--sheet DIR] [--n 6]
Steps through the clip and prints one CHECK line per problem that lasts at
least two samples (so transitions don't count):
  frame     text outside x +-7.5 / y +-4.35
  overlap   two visible texts on top of each other
  box       text wider or taller than the box (pill, panel) it sits in
  arrow     a visible arrow runs through a text
  small     text under 0.17 (0.13 inside dense diagrams is a judgement call)
  length    authored length outside 10-15 s
Times are authored seconds. A finding is a hint, not a verdict: a callout on
top of something on purpose is fine. With --sheet, n stills (last = final
frame) are tiled two by two columns into DIR/<clip>_sheet.png."""
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {"every": "0.25", "sheet": "", "n": "6"}
for i in range(0, len(argv) - 1, 2):
    opt[argv[i].lstrip("-")] = argv[i + 1]
sc = bpy.context.scene
fps, speed, slug = sc.render.fps, float(sc.get("hk_speed", 1.0)), sc.get("hk_slug", "clip")
end_t = (sc.frame_end - 1) / fps * speed


def set_time(t):
    sc.frame_set(min(sc.frame_end, max(1, int(round(1 + t / speed * fps)))))


VIS = 0.35
texts = [o for o in bpy.data.objects if o.type == "FONT"]
arrows = [o for o in bpy.data.objects if o.type == "CURVE"]
boxes = {}                                   # parent -> its rects
for o in bpy.data.objects:
    if o.type == "MESH" and o.parent and (" rect" in o.name or " outline" in o.name):
        boxes.setdefault(o.parent, []).append(o)


def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return min(p.x for p in pts), min(p.y for p in pts), max(p.x for p in pts), max(p.y for p in pts)


def curve_pts(o, n=90):
    a, b = o.data.splines[0].bezier_points
    p0, p1, p2, p3 = a.co, a.handle_right, b.handle_left, b.co
    s0, s1 = o.data.bevel_factor_start, o.data.bevel_factor_end
    for k in range(n + 1):
        u = s0 + (s1 - s0) * k / n
        yield o.matrix_world @ ((1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * p3)


seen = {}                                    # finding -> [first t, last t, samples]
step = float(opt["every"])
for k in range(int(end_t / step) + 1):
    t = k * step
    set_time(t)
    vis = []
    for o in texts:
        if o.color[3] < VIS or not o.data.body.strip():
            continue
        b = bbox(o)
        if b[2] - b[0] < 1e-3:
            continue
        vis.append((o, b, o.data.body))
        hits = []
        if b[0] < -7.5 or b[2] > 7.5 or b[1] < -4.35 or b[3] > 4.35:
            hits.append(("frame", o.data.body))
        if o.data.size * o.matrix_world.to_scale().x < 0.1695:
            hits.append(("small", "%s (%.2f)" % (o.data.body, o.data.size)))
        for r in boxes.get(o.parent, []):
            if r.color[3] < 0.5:
                continue
            rb = bbox(r)
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            if rb[0] < cx < rb[2] and rb[1] < cy < rb[3] and (rb[2] - rb[0]) > 0.5 and (
                    b[0] < rb[0] - 0.01 or b[2] > rb[2] + 0.01 or b[1] < rb[1] - 0.04 or b[3] > rb[3] + 0.04):
                hits.append(("box", o.data.body))
        for h in hits:
            seen.setdefault(h, []).append(t)
    for i in range(len(vis)):
        a = vis[i][1]
        for j in range(i + 1, len(vis)):
            b = vis[j][1]
            w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
            if w > 0.03 and h > 0.03:
                seen.setdefault(("overlap", "%r / %r" % tuple(sorted((vis[i][2], vis[j][2])))), []).append(t)
    for c in arrows:
        if c.color[3] < VIS or c.data.bevel_factor_end - c.data.bevel_factor_start < 0.05:
            continue
        pts = [(p.x, p.y) for p in curve_pts(c)]
        for o, b, body in vis:
            if any(b[0] + 0.03 < x < b[2] - 0.03 and b[1] + 0.03 < y < b[3] - 0.03 for x, y in pts):
                seen.setdefault(("arrow", "%s through %r" % (c.name, body)), []).append(t)

n = 0
for (kind, what), ts in sorted(seen.items(), key=lambda kv: kv[1][0]):
    if len(ts) >= 2:
        n += 1
        print("CHECK %-8s %5.2f-%5.2f s  %s" % (kind, ts[0], ts[-1], what))
if not 10.0 <= end_t <= 15.0:
    n += 1
    print("CHECK length   %.1f s authored" % end_t)
print("CHECKED %s: %.1f s authored, %d findings" % (slug, end_t, n), flush=True)

if opt["sheet"]:
    os.makedirs(opt["sheet"], exist_ok=True)
    sc.render.resolution_percentage = 25     # 960x540 a still
    sc.eevee.taa_render_samples = 16
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format = "PNG"
    sc.render.use_sequencer = False
    m = int(opt["n"])
    tmp = os.path.join(opt["sheet"], ".%s_tmp.png" % slug)
    W, H, G = 960, 540, 8
    rows = (m + 1) // 2
    sheet = np.zeros((rows * (H + G), 2 * W + G, 4), dtype=np.float32)
    sheet[:] = (0.35, 0.35, 0.35, 1.0)
    for i in range(m):
        set_time(end_t * (i + 1) / m)
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp, check_existing=False)
        px = np.empty(W * H * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        bpy.data.images.remove(im)
        r, c = i // 2, i % 2
        y0 = (rows - 1 - r) * (H + G)        # Blender images start at the bottom
        sheet[y0:y0 + H, c * (W + G):c * (W + G) + W] = px.reshape(H, W, 4)
    os.remove(tmp)
    out = bpy.data.images.new("sheet", sheet.shape[1], sheet.shape[0], alpha=False)
    out.pixels.foreach_set(sheet.ravel())
    out.filepath_raw = os.path.join(opt["sheet"], slug + "_sheet.png")
    out.file_format = "PNG"
    out.save()
    print("SHEET " + out.filepath_raw, flush=True)
