"""Render PNG stills of a built clip, for review.
   blender -b build/<topic>/<clip>.blend --python common/stills.py -- --out DIR [--times 1.0,3.5,...] [--n 6] [--pct 50]
--times are AUTHORED seconds (the t values in the clip script); the topic's
speed is applied for you. File names carry the authored time too, so a bad
still points straight at the line in the script.
Without --times, n stills spread over the clip (the last one is the final frame)."""
import bpy, os, sys
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {"out": "render/stills", "times": "", "n": "6", "pct": "50"}
for i in range(0, len(argv) - 1, 2):
    opt[argv[i].lstrip("-")] = argv[i + 1]
sc = bpy.context.scene
fps = sc.render.fps
sc.render.resolution_percentage = int(opt["pct"])
sc.eevee.taa_render_samples = 16
sc.render.image_settings.media_type = "IMAGE"
sc.render.image_settings.file_format = "PNG"
slug = sc.get("hk_slug", "clip")
speed = float(sc.get("hk_speed", 1.0))
end_t = (sc.frame_end - 1) / fps * speed   # authored seconds
if opt["times"]:
    times = [float(x) for x in opt["times"].split(",")]
else:
    n = int(opt["n"])
    times = [end_t * (i + 1) / n for i in range(n)]
os.makedirs(opt["out"], exist_ok=True)
for t in times:
    f = min(sc.frame_end, max(1, int(round(1 + t / speed * fps))))
    sc.frame_set(f)
    sc.render.filepath = os.path.join(opt["out"], "%s_%05.2fs.png" % (slug, t))
    bpy.ops.render.render(write_still=True)
    print("STILL " + sc.render.filepath, flush=True)
