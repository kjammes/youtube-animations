"""Per-render overrides applied by render.sh (never saved into the .blend).

Environment:
  HK_OUT    output file path
  HK_MODE   "preview" (960x540, fast) or "4k" (3840x2160, the file's own settings)
  HK_ALPHA  "1": transparent background, ProRes 4444 .mov (for overlays)
  HK_SFX    "0": silent video (sound strips muted)
  HK_WAV    if set: also write the clip's sound effects alone to this WAV, for
            editors who want them on their own audio track
"""
import bpy
import os

sc = bpy.context.scene
sc.render.filepath = os.environ["HK_OUT"]
mode = os.environ.get("HK_MODE", "4k")
alpha = os.environ.get("HK_ALPHA") == "1"
sfx = os.environ.get("HK_SFX", "1") != "0"
strips = list(sc.sequence_editor.strips_all) if sc.sequence_editor else []

if mode == "preview":
    sc.render.resolution_percentage = 25
    sc.eevee.taa_render_samples = 8
    sc.render.ffmpeg.constant_rate_factor = "MEDIUM"
    sc.render.ffmpeg.ffmpeg_preset = "REALTIME"

if alpha:
    # Drop the dot grid; panels and text stay, everything else is transparent.
    for o in bpy.data.collections["BG (hidden in --alpha renders)"].objects:
        if o.type != "CAMERA":
            o.hide_render = True
    sc.render.film_transparent = True
    im = sc.render.image_settings
    im.media_type = "VIDEO"
    im.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "QUICKTIME"
    sc.render.ffmpeg.codec = "PRORES"
    sc.render.ffmpeg.ffmpeg_prores_profile = "4444"
    im.color_mode = "RGBA"

if not sfx or not strips:
    for s in strips:
        s.mute = True
    sc.render.ffmpeg.audio_codec = "NONE"
elif os.environ.get("HK_WAV"):
    bpy.ops.sound.mixdown(filepath=os.environ["HK_WAV"], check_existing=False, container="WAV",
                          codec="PCM", format="S16", mixrate=48000)

r = sc.render
print("HK_FRAMES=%d HK_FPS=%d HK_RES=%dx%d HK_SOUNDS=%d" % (sc.frame_end - sc.frame_start + 1, r.fps,
      r.resolution_x * r.resolution_percentage // 100, r.resolution_y * r.resolution_percentage // 100,
      len(strips) if sfx else 0), flush=True)
