"""
animkit: the shared toolkit for every topic's clips (topics/<topic>/clips/*.py).

A clip script is run by common/run_clip.py, which puts common/ and the topic's
own folder on sys.path and loads topics/<topic>/topic.json into TOPIC. The
script builds a 2D scene from the pieces below and calls clip.finish(). The look
follows the flat style of ../intro-animation (build_flat.py):

  * flat, unlit, single-colour shapes, seen through an orthographic camera;
  * depth is only draw order (the z of each object);
  * the jayeshkarli.dev palette and SF Mono, on the site's dark dot grid.

Coordinates: the frame is 16 x 9 units, centred on the origin, x right, y up.
At 4K one unit is 240 px.

Time: clips are AUTHORED in seconds at normal speed. TOPIC["speed"] (e.g. 0.5)
scales the whole timeline when it is baked to frames, sounds included, so a
topic can be slowed down or sped up without touching any clip.

Animation: every change is a tween between two times. Tweens are stored per
property and baked into real Blender keyframes with Blender's own easing
(CUBIC / QUINT / BACK ...), so each .blend stays small and editable. Tweens on
one property must be authored in time order: an overlap raises an error,
which catches timing mistakes when the clip is built.

Sound: clip.sfx(t, event) records a sound cue; pop(), notes, typing, captions,
table changes and arrows add their own. Events map to CC0 sound files in
common/sfx/sfx.json. finish() turns the cues into sound strips in the .blend's
sequencer (packed), so renders and the .blend itself carry the sound.

Colour and opacity live on the object (Object.color = RGBA), read by one shared
material through an Object Info node, so any shape or text can fade or change
colour without its own material.
"""

import bpy
import json
import math
import os
import random
import re
import sys

from bpy_extras import anim_utils

# ---------------------------------------------------------------------------
# Palette (jayeshkarli.dev) and a few semantic colours
# ---------------------------------------------------------------------------
RED = "#ff304f"        # brand red: the thing that is changing right now
BG = "#111111"
DOT = "#262626"
PANEL = "#1a1a1a"
PANEL_HI = "#222222"
LINE = "#333333"
WHITE = "#f5f5f5"
MUTED = "#a1a1a1"
DIM = "#5c5c5c"        # dead / gone
GREEN = "#3ddc97"      # live / visible
AMBER = "#ffb547"      # dead tuple, still taking space
BLUE = "#5ab0ff"       # pointers, redirects

COMMON = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(COMMON, "sfx")

# Filled by run_clip.py from topics/<topic>/topic.json
TOPIC = {"name": "topic", "kicker": "", "speed": 1.0, "fps": 30}

FRAME_W, FRAME_H = 16.0, 9.0
RES_X, RES_Y = 3840, 2160

# Draw order (z). A higher value is drawn in front.
Z_BG, Z_PANEL, Z_ROW, Z_TEXT, Z_ARROW, Z_FX, Z_COVER, Z_TOP = 0.0, 1.0, 1.3, 1.6, 2.2, 3.0, 3.6, 4.5


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def lin(h):
    """'#rrggbb' -> linear (r, g, b)."""
    h = h.lstrip("#")
    return tuple(srgb_to_linear(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = {"out": None, "fps": int(TOPIC.get("fps", 30)), "clip": None, "sfx": 1}
    i = 0
    while i < len(argv):
        k = argv[i].lstrip("-")
        if k in ("out", "fps", "clip", "sfx") and i + 1 < len(argv):
            opts[k] = int(argv[i + 1]) if k in ("fps", "sfx") else argv[i + 1]
            i += 2
        else:
            print("  [warn] ignoring unknown argument:", argv[i])
            i += 1
    return opts


# ---------------------------------------------------------------------------
# Tweens -> keyframes
# ---------------------------------------------------------------------------
EASES = {
    "linear": ("LINEAR", None),
    "step": ("CONSTANT", None),
    "in": ("CUBIC", "EASE_IN"),
    "out": ("CUBIC", "EASE_OUT"),
    "inout": ("CUBIC", "EASE_IN_OUT"),
    "out5": ("QUINT", "EASE_OUT"),
    "inout5": ("QUINT", "EASE_IN_OUT"),
    "expo": ("EXPO", "EASE_OUT"),
    "back": ("BACK", "EASE_OUT"),
    "sine": ("SINE", "EASE_IN_OUT"),
}
EPS = 0.002   # seconds; an "instant" change still needs two keys


class Track:
    def __init__(self, idb, path, index, v0):
        self.idb, self.path, self.index, self.v0 = idb, path, index, v0
        self.keys = []          # [t, value, ease of the segment that starts here]

    def value(self):
        return self.keys[-1][1] if self.keys else self.v0

    def last_t(self):
        return self.keys[-1][0] if self.keys else -1e9


class Animator:
    def __init__(self, fps):
        self.fps = fps
        self.tracks = {}

    def _track(self, idb, path, index):
        k = (type(idb).__name__, idb.name, path, index)
        tr = self.tracks.get(k)
        if tr is None:
            v = getattr(idb, path)
            v0 = v[index] if index >= 0 else v
            tr = self.tracks[k] = Track(idb, path, index, float(v0))
        return tr

    def tween(self, idb, path, index, t0, t1, v1, ease="out"):
        tr = self._track(idb, path, index)
        if t0 < tr.last_t() - 1e-6:
            raise ValueError("overlapping tween on %s.%s[%d]: starts at %.3f s, the previous one ends at %.3f s"
                             % (idb.name, path, index, t0, tr.last_t()))
        if t1 <= t0:
            t1, ease = t0 + EPS, "step"
        v0 = tr.value()
        if tr.keys and abs(tr.keys[-1][0] - t0) < 1e-6:
            tr.keys[-1][2] = ease
        else:
            tr.keys.append([t0, v0, ease])
        tr.keys.append([t1, float(v1), "linear"])

    def value(self, idb, path, index):
        return self._track(idb, path, index).value()

    def end_time(self):
        return max((tr.last_t() for tr in self.tracks.values()), default=0.0)

    def bake(self, frame_of):
        n = 0
        for tr in self.tracks.values():
            if not tr.keys:
                continue
            idb = tr.idb
            for t, v, _ in tr.keys:
                if tr.index >= 0:
                    getattr(idb, tr.path)[tr.index] = v
                    idb.keyframe_insert(tr.path, index=tr.index, frame=frame_of(t))
                else:
                    setattr(idb, tr.path, v)
                    idb.keyframe_insert(tr.path, frame=frame_of(t))
            ad = idb.animation_data
            cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
            fc = cb.fcurves.find(tr.path, index=max(tr.index, 0))
            pts = sorted(fc.keyframe_points, key=lambda p: p.co.x)
            if len(pts) != len(tr.keys):
                raise RuntimeError("keyframes merged on %s.%s[%d]: %d keys for %d tweens"
                                   % (idb.name, tr.path, tr.index, len(pts), len(tr.keys)))
            for kp, (_, _, ease) in zip(pts, tr.keys):
                interp, easing = EASES[ease]
                kp.interpolation = interp
                if easing:
                    kp.easing = easing
                if interp == "BACK":
                    kp.back = 1.3
            n += len(pts)
        return n


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------
def rounded_rect_pts(w, h, r, arc=16):
    """Perimeter of a rounded rectangle centred on the origin, counter-clockwise."""
    hw, hh = w / 2, h / 2
    r = max(0.0, min(r, hw, hh))
    if r < 1e-4:
        return [(hw, -hh), (hw, hh), (-hw, hh), (-hw, -hh)]
    pts = []
    for cx, cy, a0 in ((hw - r, -(hh - r), 270), (hw - r, hh - r, 0), (-(hw - r), hh - r, 90), (-(hw - r), -(hh - r), 180)):
        for k in range(arc + 1):
            a = math.radians(a0 + 90 * k / arc)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def fan(perimeter):
    n = len(perimeter)
    verts = [(0.0, 0.0)] + list(perimeter)
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    return verts, faces


def ring(outer, inner):
    n = len(outer)
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return list(outer) + list(inner), faces


def circle_pts(r, n=64):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# ---------------------------------------------------------------------------
# Scene items
# ---------------------------------------------------------------------------
class Item:
    """Anything placed in the frame. A Shape is one Blender object with a
    colour; a Group is an empty with child items."""

    def __init__(self, clip, obj):
        self.clip, self.obj = clip, obj

    # --- transforms ---------------------------------------------------------
    @property
    def x(self):
        return self.clip.anim.value(self.obj, "location", 0)

    @property
    def y(self):
        return self.clip.anim.value(self.obj, "location", 1)

    def move(self, t, x=None, y=None, dur=0.5, ease="out"):
        if x is not None:
            self.clip.anim.tween(self.obj, "location", 0, t, t + dur, x, ease)
        if y is not None:
            self.clip.anim.tween(self.obj, "location", 1, t, t + dur, y, ease)
        return self

    def move_by(self, t, dx=0.0, dy=0.0, dur=0.5, ease="out"):
        return self.move(t, self.x + dx if dx else None, self.y + dy if dy else None, dur, ease)

    def scale(self, t, s, dur=0.4, ease="out", sy=None):
        self.clip.anim.tween(self.obj, "scale", 0, t, t + dur, s, ease)
        self.clip.anim.tween(self.obj, "scale", 1, t, t + dur, s if sy is None else sy, ease)
        return self

    def scale_x(self, t, s, dur=0.4, ease="out"):
        self.clip.anim.tween(self.obj, "scale", 0, t, t + dur, s, ease)
        return self

    def rotate(self, t, deg, dur=0.4, ease="out"):
        self.clip.anim.tween(self.obj, "rotation_euler", 2, t, t + dur, math.radians(deg), ease)
        return self

    def set_scale_now(self, s, sy=None):
        """Initial scale (before any tween)."""
        self.obj.scale = (s, s if sy is None else sy, 1.0)
        return self

    # --- appearance (defined by subclasses) ----------------------------------
    def fade(self, t, a, dur=0.35, ease="out"):
        raise NotImplementedError

    def tint(self, t, hex_color, dur=0.3, ease="out"):
        raise NotImplementedError

    def show(self, t, dur=0.35, ease="out"):
        return self.fade(t, 1.0, dur, ease)

    def hide(self, t, dur=0.3, ease="out"):
        return self.fade(t, 0.0, dur, ease)

    def pop(self, t, dur=0.45, from_scale=0.6, sfx="pop"):
        """Fade in while scaling up with a small overshoot (and a pop sound;
        sfx=None for silence, or another event such as "confirm")."""
        if sfx:
            self.clip.sfx(t, sfx)
        self.set_scale_now(from_scale)
        self.fade(t, 1.0, dur * 0.6)
        self.scale(t, 1.0, dur, "back")
        return self

    def rise(self, t, dy=0.25, dur=0.45, sfx=None):
        """Fade in while sliding up into place (silent unless sfx is given)."""
        if sfx:
            self.clip.sfx(t, sfx)
        y = self.obj.location.y
        self.obj.location.y = y - dy
        self.fade(t, 1.0, dur * 0.8)
        self.move(t, y=y, dur=dur, ease="out")
        return self


class Shape(Item):
    def __init__(self, clip, obj, color, alpha=0.0, follow=True):
        super().__init__(clip, obj)
        self.follow = follow      # does a group fade/tint include this shape?
        r, g, b = lin(color)
        obj.color = (r, g, b, alpha)

    def leaves(self):
        return [self]

    def fade(self, t, a, dur=0.35, ease="out"):
        self.clip.anim.tween(self.obj, "color", 3, t, t + dur, a, ease)
        return self

    def tint(self, t, hex_color, dur=0.3, ease="out"):
        for i, c in enumerate(lin(hex_color)):
            self.clip.anim.tween(self.obj, "color", i, t, t + dur, c, ease)
        return self


class Group(Item):
    def __init__(self, clip, x=0.0, y=0.0, z=0.0, parent=None, name="Group"):
        obj = bpy.data.objects.new(name, None)
        obj.empty_display_size = 0.2
        clip.coll.objects.link(obj)
        if parent is not None:
            obj.parent = parent.obj
        obj.location = (x, y, z)
        super().__init__(clip, obj)
        self.kids = []

    def add(self, item):
        item.obj.parent = self.obj
        item.group = self
        self.kids.append(item)
        return item

    def leaves(self):
        out = []
        for k in self.kids:
            out += [l for l in k.leaves() if l.follow]
        return out

    def fade(self, t, a, dur=0.35, ease="out"):
        for l in self.leaves():
            l.fade(t, a, dur, ease)
        return self

    def tint(self, t, hex_color, dur=0.3, ease="out"):
        for l in self.leaves():
            l.tint(t, hex_color, dur, ease)
        return self

    def stagger_in(self, t, gap=0.06, dur=0.4, dy=0.18):
        for i, k in enumerate(self.kids):
            k.rise(t + i * gap, dy=dy, dur=dur)
        return self


# ---------------------------------------------------------------------------
# The clip: scene, camera, background, fonts, materials, render settings
# ---------------------------------------------------------------------------
FONT_DIR_CANDIDATES = [
    "/System/Applications/Utilities/Terminal.app/Contents/Resources/Fonts",
    "/Applications/Utilities/Terminal.app/Contents/Resources/Fonts",
]


class Clip:
    def __init__(self, slug, title, kicker=None, number=None):
        self.opts = parse_args()
        self.slug, self.title = slug, title
        self.fps = self.opts["fps"]
        self.speed = float(TOPIC.get("speed", 1.0))
        self.anim = Animator(self.fps)
        self._n = 0
        self.cues = []                      # (authored t, event, volume)
        kicker = TOPIC.get("kicker", "") if kicker is None else kicker

        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.scene.name = (kicker or TOPIC.get("name", "")) + " · " + title
        self.coll_bg = bpy.data.collections.new("BG (hidden in --alpha renders)")
        self.coll = bpy.data.collections.new("Clip")
        self.scene.collection.children.link(self.coll_bg)
        self.scene.collection.children.link(self.coll)

        self._materials()
        self._fonts()
        self._camera_world()
        self._background()
        if title:
            self._kicker(kicker, title, number)

    # --- setup ----------------------------------------------------------------
    def _materials(self):
        def mat(name, culling):
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            nt = m.node_tree
            nt.nodes.clear()
            oi = nt.nodes.new("ShaderNodeObjectInfo")
            em = nt.nodes.new("ShaderNodeEmission")
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(oi.outputs["Color"], em.inputs["Color"])
            nt.links.new(oi.outputs["Alpha"], mix.inputs["Fac"])
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(em.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
            m.surface_render_method = "BLENDED"
            m.use_backface_culling = culling
            if hasattr(m, "use_transparency_overlap"):
                m.use_transparency_overlap = False
            return m

        self.m_flat = mat("Flat (object colour)", False)
        self.m_tube = mat("Stroke (object colour)", True)

    def _fonts(self):
        self.fonts = {}
        for d in FONT_DIR_CANDIDATES:
            if os.path.isdir(d):
                for w, f in (("regular", "SF-Mono-Regular.otf"), ("medium", "SF-Mono-Medium.otf"),
                             ("bold", "SF-Mono-Bold.otf"), ("heavy", "SF-Mono-Heavy.otf")):
                    p = os.path.join(d, f)
                    if os.path.exists(p):
                        self.fonts[w] = bpy.data.fonts.load(p)
                break
        if not self.fonts:
            alt = "/System/Library/Fonts/Supplemental/PTMono.ttc"
            if os.path.exists(alt):
                f = bpy.data.fonts.load(alt)
                self.fonts = {w: f for w in ("regular", "medium", "bold", "heavy")}
            print("  [warn] SF Mono not found; using a fallback font")
        for f in self.fonts.values():
            try:
                f.pack()
            except Exception:
                pass
        # metrics at size 1 (monospace)
        a = self._probe("M" * 10)
        b = self._probe("M")
        self.ADV = ((a[2] - a[0]) - (b[2] - b[0])) / 9.0
        self.CAP = self._probe("H")[3]

    def _probe(self, body):
        cu = bpy.data.curves.new("_probe", "FONT")
        cu.body = body
        if self.fonts:
            cu.font = self.fonts.get("regular")
        o = bpy.data.objects.new("_probe", cu)
        self.coll.objects.link(o)
        bpy.context.view_layer.update()
        xs = [c[0] for c in o.bound_box]
        ys = [c[1] for c in o.bound_box]
        bpy.data.objects.remove(o)
        bpy.data.curves.remove(cu)
        return min(xs), min(ys), max(xs), max(ys)

    def _camera_world(self):
        cd = bpy.data.cameras.new("Camera")
        cd.type = "ORTHO"
        cd.ortho_scale = FRAME_W
        cd.clip_start, cd.clip_end = 0.1, 200.0
        cam = bpy.data.objects.new("Camera (orthographic)", cd)
        self.coll_bg.objects.link(cam)
        cam.location = (0.0, 0.0, 60.0)
        self.scene.camera = cam
        self.cam = cam
        w = bpy.data.worlds.new("BG")
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs["Color"].default_value = lin(BG) + (1.0,)
        self.scene.world = w

    def _background(self):
        """The site's dot grid, as one opaque plane behind everything."""
        m = bpy.data.materials.new("Dot grid")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        scl = nt.nodes.new("ShaderNodeVectorMath"); scl.operation = "SCALE"; scl.inputs["Scale"].default_value = 1 / 0.5
        flat = nt.nodes.new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"; flat.inputs[1].default_value = (1, 1, 0)
        frac = nt.nodes.new("ShaderNodeVectorMath"); frac.operation = "FRACTION"
        sub = nt.nodes.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0)
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
        dot = nt.nodes.new("ShaderNodeMath"); dot.operation = "LESS_THAN"; dot.inputs[1].default_value = 0.028 / 0.5
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["A"].default_value = lin(BG) + (1,)
        mix.inputs["B"].default_value = lin(DOT) + (1,)
        em = nt.nodes.new("ShaderNodeEmission")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(geo.outputs["Position"], scl.inputs[0])
        nt.links.new(scl.outputs[0], flat.inputs[0])
        nt.links.new(flat.outputs[0], frac.inputs[0])
        nt.links.new(frac.outputs[0], sub.inputs[0])
        nt.links.new(sub.outputs[0], ln.inputs[0])
        nt.links.new(ln.outputs["Value"], dot.inputs[0])
        nt.links.new(dot.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs[0])
        me = bpy.data.meshes.new("BG")
        me.from_pydata([(-12, -7, 0), (12, -7, 0), (12, 7, 0), (-12, 7, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(m)
        o = bpy.data.objects.new("BG dot grid", me)
        self.coll_bg.objects.link(o)

    def _kicker(self, kicker, title, number):
        """Small label, top left: a red square, 'POSTGRES HEAP / 07', the title."""
        g = Group(self, -7.35, 4.0, Z_TOP, name="Kicker")
        sq = self.rect(0.16, 0.16, RED, x=0.08, y=0.0, z=0, parent=g, radius=0.03)
        k = kicker.upper() + ("  %02d" % number if number is not None else "")
        t1 = self.text(k, 0.32, 0.0, size=0.2, color=MUTED, weight="medium", parent=g)
        t2 = self.text(title, 0.32 + (len(k) + 2) * self.ADV * 0.2, 0.0, size=0.2, color=WHITE, weight="bold", parent=g)
        g.show(0.0, 0.4)
        self.kicker = g

    # --- naming ---------------------------------------------------------------
    def _name(self, base):
        self._n += 1
        return "%03d %s" % (self._n, base)

    # --- primitives -------------------------------------------------------------
    def _mesh(self, name, verts, faces, color, x, y, z, parent, alpha, follow, mat=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(v[0], v[1], 0.0) for v in verts], [], faces)
        me.materials.append(mat or self.m_flat)
        o = bpy.data.objects.new(name, me)
        self.coll.objects.link(o)
        o.location = (x, y, z)
        s = Shape(self, o, color, alpha, follow)
        if parent is not None:
            parent.add(s)
        return s

    def rect(self, w, h, color, x=0.0, y=0.0, z=Z_PANEL, parent=None, radius=0.0, alpha=0.0, follow=True, anchor="center"):
        """Filled (rounded) rectangle. anchor: center | left | right | top | topleft."""
        pts = rounded_rect_pts(w, h, radius)
        dx = {"left": w / 2, "right": -w / 2, "topleft": w / 2}.get(anchor, 0.0)
        dy = {"top": -h / 2, "topleft": -h / 2, "bottom": h / 2}.get(anchor, 0.0)
        pts = [(px + dx, py + dy) for px, py in pts]
        verts, faces = fan(pts)
        verts[0] = (dx, dy)
        return self._mesh(self._name("rect"), verts, faces, color, x, y, z, parent, alpha, follow)

    def outline(self, w, h, color, lw=0.03, x=0.0, y=0.0, z=Z_PANEL, parent=None, radius=0.0, alpha=0.0, follow=True):
        outer = rounded_rect_pts(w, h, radius)
        inner = rounded_rect_pts(w - 2 * lw, h - 2 * lw, max(0.0, radius - lw))
        if len(inner) != len(outer):          # radius collapsed on the inner one
            inner = rounded_rect_pts(w - 2 * lw, h - 2 * lw, 1e-3) if radius < 1e-4 else rounded_rect_pts(w - 2 * lw, h - 2 * lw, radius * 0.5)
        verts, faces = ring(outer, inner)
        return self._mesh(self._name("outline"), verts, faces, color, x, y, z, parent, alpha, follow)

    def box(self, w, h, fill=PANEL, stroke=LINE, lw=0.025, x=0.0, y=0.0, z=Z_PANEL, parent=None, radius=0.08, name="Box"):
        """A panel: fill + outline, as a group centred on (x, y)."""
        g = Group(self, x, y, z, parent, name=self._name(name))
        if fill:
            self.rect(w, h, fill, parent=g, z=0.0, radius=radius)
        if stroke:
            self.outline(w, h, stroke, lw, parent=g, z=0.01, radius=radius)
        g.w, g.h = w, h
        return g

    def disc(self, r, color, x=0.0, y=0.0, z=Z_FX, parent=None, alpha=0.0, follow=True, n=48):
        verts, faces = fan(circle_pts(r, n))
        return self._mesh(self._name("disc"), verts, faces, color, x, y, z, parent, alpha, follow)

    def tri(self, size, color, x=0.0, y=0.0, z=Z_ARROW, parent=None, alpha=0.0, follow=True, deg=0.0):
        """Arrow head: tip at the origin, pointing +x (rotate with deg)."""
        verts = [(0.0, 0.0), (-size, size * 0.58), (-size, -size * 0.58)]
        s = self._mesh(self._name("head"), verts, [(0, 1, 2)], color, x, y, z, parent, alpha, follow)
        s.obj.rotation_euler[2] = math.radians(deg)
        return s

    def bar(self, length, width, color, x=0.0, y=0.0, z=Z_FX, parent=None, alpha=0.0, follow=True):
        """A horizontal line from x to x + length; its origin is the left end,
        so scale_x(0 -> 1) draws it on from the left."""
        verts = [(0, -width / 2), (length, -width / 2), (length, width / 2), (0, width / 2)]
        return self._mesh(self._name("bar"), verts, [(0, 1, 2, 3)], color, x, y, z, parent, alpha, follow)

    def text(self, body, x=0.0, y=0.0, size=0.3, color=WHITE, align="left", weight="regular",
             z=Z_TEXT, parent=None, alpha=0.0, follow=True):
        """Text whose capitals are vertically centred on y."""
        cu = bpy.data.curves.new(self._name("text"), "FONT")
        cu.body = body
        if self.fonts:
            cu.font = self.fonts.get(weight, self.fonts.get("regular"))
        cu.size = size
        cu.align_x = {"left": "LEFT", "center": "CENTER", "right": "RIGHT"}[align]
        cu.align_y = "BOTTOM_BASELINE"
        cu.resolution_u = 10
        cu.materials.append(self.m_flat)
        o = bpy.data.objects.new(cu.name, cu)
        self.coll.objects.link(o)
        o.location = (x, y - self.CAP * size / 2, z)
        s = Text(self, o, color, alpha, follow)
        s.body, s.size, s.align, s.weight, s.cy = body, size, align, weight, y
        if parent is not None:
            parent.add(s)
        return s

    def text_w(self, body, size):
        return len(body) * self.ADV * size

    def arrow(self, p0, p1, h0=None, h1=None, color=MUTED, width=0.04, head=0.15, z=Z_ARROW, parent=None):
        return Arrow(self, p0, p1, h0, h1, color, width, head, z, parent)

    def pill(self, body, x, y, size=0.2, fill=RED, ink=BG, z=Z_FX, parent=None, weight="bold", pad=0.16, align="center"):
        """Rounded label. align is where (x, y) sits on the pill: center | left | right."""
        w = self.text_w(body, size) + 2 * pad
        h = size * 1.55
        dx = {"left": w / 2, "right": -w / 2}.get(align, 0.0)
        g = Group(self, x + dx, y, z, parent, name=self._name("pill"))
        self.rect(w, h, fill, parent=g, z=0.0, radius=h / 2)
        self.text(body, 0.0, 0.0, size, ink, "center", weight, z=0.05, parent=g)
        g.w, g.h = w, h
        return g

    # --- composite helpers -------------------------------------------------------
    def sql(self, t, body, y=3.15, size=0.27, type_cps=34.0, x=None, prompt="=#"):
        """A psql line that types itself in, with SQL keywords in red. prompt:
        "=#" for psql, "mysql>" for MySQL, "sql>" when both databases run it.
        Hide it with chip.fade(t, 0.0), at least 1 s after chip.t_done (the cursor blinks until then)."""
        keywords = {"SELECT", "FROM", "WHERE", "UPDATE", "SET", "INSERT", "INTO", "VALUES",
                    "DELETE", "VACUUM", "FULL", "AND", "OR", "BETWEEN", "ALTER", "TABLE", "EXPLAIN",
                    "ANALYZE", "CREATE", "INDEX", "ON", "ORDER", "BY", "CLUSTER", "BEGIN", "COMMIT", "ROLLBACK",
                    "START", "TRANSACTION", "WITH", "FOR", "SHARE", "NOWAIT", "SKIP", "LOCKED", "LIMIT", "DESC", "ASC",
                    "LIKE", "IN", "OPTIMIZE", "CHECKPOINT", "INCLUDE", "PRIMARY", "KEY", "COLUMN", "STORAGE", "EXTERNAL",
                    "SHOW", "STATUS", "USING"}
        cw = self.ADV * size
        full = prompt + " " + body
        w = len(full) * cw + 0.6
        h = size * 2.3
        x0 = -w / 2 if x is None else x
        g = Group(self, x0, y, Z_PANEL, name=self._name("SQL"))
        self.rect(w, h, PANEL, x=w / 2, y=0, z=0.0, parent=g, radius=0.1)
        self.outline(w, h, LINE, 0.025, x=w / 2, y=0, z=0.01, parent=g, radius=0.1)
        tx = 0.3
        self.text(prompt, tx, 0, size, MUTED, weight="medium", parent=g, z=0.1)
        tx += (len(prompt) + 1) * cw
        # tokens, monospace: each token starts at its column
        for m in re.finditer(r"'[^']*'|[A-Za-z_][A-Za-z_0-9.]*|\d+|\S", body):
            tok = m.group(0)
            if tok.upper() in keywords and tok.isupper():
                color = RED
            elif tok.startswith("'") or tok.isdigit():
                color = AMBER
            else:
                color = WHITE
            self.text(tok, tx + m.start() * cw, 0, size, color, weight="bold" if color == RED else "medium", parent=g, z=0.1)
        # typing: a panel-coloured cover pulls back one character at a time. It is only there while
        # the line types, so it never shows on the empty grid or over another chip in the same place
        n = len(body)
        cover = self.rect(n * cw + 0.25, h - 0.06, PANEL, x=tx - 0.02, y=0, z=0.2, parent=g, anchor="left", alpha=0.0, follow=False)
        cover.obj.name = self._name("typing cover")     # not a "rect": check.py measures text against those
        cur = self.rect(cw * 0.95, size * 1.15, RED, x=tx + cw * 0.475, y=0, z=0.3, parent=g, follow=False)
        g.show(t, 0.3)
        cover.fade(t, 1.0, 0)
        cur.fade(t, 1.0, 0.1)
        t0 = t + 0.35
        dt = 1.0 / type_cps
        full_w = n * cw + 0.25
        self.sfx(t, "appear", 0.6)
        for i in range(1, n + 1):
            ti = t0 + i * dt
            if body[i - 1] != " ":
                self.sfx(ti, "type")
            cover.move(ti, x=tx - 0.02 + i * cw, dur=0, ease="step")
            cover.scale_x(ti, max(1e-3, (full_w - i * cw) / full_w), dur=0)
            cur.move(ti, x=tx + i * cw + cw * 0.475, dur=0)
        t_done = t0 + n * dt
        cover.fade(t_done + 0.02, 0.0, 0)
        # blink twice, then go
        for k in range(2):
            cur.fade(t_done + 0.12 + k * 0.36, 0.0, 0.01, "step")
            cur.fade(t_done + 0.30 + k * 0.36, 1.0, 0.01, "step")
        cur.fade(t_done + 0.85, 0.0, 0.15)
        g.t_done = t_done
        g.w = w
        return g

    def steps(self, items, y=-3.95, size=0.25):
        """Numbered captions at the bottom: [(t_in, text), ...]. Each one
        replaces the previous one. Returns the groups."""
        out = []
        for i, it in enumerate(items):
            t_in, body = it[0], it[1]
            num = it[2] if len(it) > 2 else str(i + 1)
            w = self.text_w(body, size) + (0.62 if num else 0.0)
            g = Group(self, -w / 2, y, Z_TOP, name=self._name("Step"))
            if num:
                self.disc(0.2, RED, x=0.2, y=0, z=0.0, parent=g)
                self.text(num, 0.2, 0, 0.21, BG, "center", "heavy", z=0.05, parent=g)
                self.text(body, 0.62, 0, size, WHITE, weight="medium", parent=g)
            else:
                self.text(body, 0.0, 0, size, WHITE, weight="medium", parent=g)
            if i > 0:
                prev = out[-1]
                prev.fade(t_in - 0.02, 0.0, 0.18)
                prev.move_by(t_in - 0.02, dy=0.15, dur=0.2)
            g.rise(t_in + 0.14, dy=0.18, dur=0.4, sfx="step")
            out.append(g)
        return out

    def note(self, t, body, x, y, size=0.22, color=MUTED, align="left", weight="medium", z=Z_FX, parent=None,
             sfx="note"):
        s = self.text(body, x, y, size, color, align, weight, z=z, parent=parent)
        s.rise(t, dy=0.12, dur=0.35, sfx=sfx)
        return s

    def line(self, p0, p1, color=LINE, width=0.03, z=Z_ARROW):
        """A straight stroke without a head (draw() grows it from p0)."""
        d = ((p1[0] - p0[0]) / 3, (p1[1] - p0[1]) / 3)
        a = Arrow(self, p0, p1, d, (-d[0], -d[1]), color, width, 0.0, z, None)
        a.head.obj.scale = (0, 0, 0)
        return a

    def bracket(self, x0, x1, y, label=None, color=MUTED, up=True, size=0.2, tick=0.14, weight="medium"):
        """A horizontal bracket from x0 to x1 with ticks, and a label beyond it."""
        g = Group(self, 0, 0, Z_FX, name=self._name("bracket"))
        sgn = 1 if up else -1
        self.bar(x1 - x0, 0.025, color, x=x0, y=y, z=0, parent=g)
        self.rect(0.025, tick, color, x=x0 + 0.0125, y=y - sgn * tick / 2, z=0, parent=g)
        self.rect(0.025, tick, color, x=x1 - 0.0125, y=y - sgn * tick / 2, z=0, parent=g)
        if label:
            self.text(label, (x0 + x1) / 2, y + sgn * (size * 0.9 + 0.08), size, color, "center", weight, z=0, parent=g)
        return g

    def mini_page(self, x, y, w=1.05, h=1.25, label=None, ticks=4, seed=0, parent=None, label_size=0.18):
        """A small page box with a few tuple lines inside, centred on (x, y)."""
        import random
        rnd = random.Random(seed)
        g = Group(self, x, y, Z_PANEL, parent, name=self._name("page"))
        self.rect(w, h, PANEL, z=0.0, parent=g, radius=0.06)
        g.frame = self.outline(w, h, LINE, 0.025, z=0.01, parent=g, radius=0.06)
        g.ticks = []
        for i in range(ticks):
            L = (w - 0.3) * rnd.uniform(0.45, 1.0)
            ty = h / 2 - 0.25 - i * (h - 0.4) / max(1, ticks - 1) if ticks > 1 else 0
            g.ticks.append(self.bar(L, 0.07, MUTED, x=-w / 2 + 0.15, y=ty, z=0.02, parent=g))
        g.hl = self.rect(w, h, RED, z=0.03, parent=g, radius=0.06, follow=False)
        if label is not None:
            g.label = self.text(label, 0, h / 2 + 0.22, label_size, MUTED, "center", "medium", z=0.02, parent=g)
        g.w, g.h = w, h
        return g

    # --- sound --------------------------------------------------------------------
    def sfx(self, t, event, volume=1.0):
        """Play sound event (see common/sfx/sfx.json) at authored time t."""
        if event not in SFX["events"]:
            raise KeyError("unknown sound event %r (add it to common/sfx/sfx.json)" % event)
        self.cues.append((t, event, volume))

    def _bake_sound(self):
        """Cues -> sound strips in the sequencer. Repeats of one event closer
        than its min_gap (real seconds) are dropped, so staggered pops don't
        machine-gun."""
        if not self.opts.get("sfx", 1):
            return 0
        sc = self.scene
        se = sc.sequence_editor_create()
        rnd = random.Random(self.slug)
        last = {}
        ends = []                   # per channel: last frame used
        loaded = {}
        n = 0
        for t, ev, vol in sorted(self.cues, key=lambda c: c[0]):
            spec = SFX["events"][ev]
            real = t / self.speed
            if real - last.get(ev, -9) < spec.get("min_gap", 0.08):
                continue
            last[ev] = real
            rel = rnd.choice(spec["files"])
            path = os.path.join(SFX_DIR, rel)
            f0 = max(1, int(round(self.frame_of(t))))
            ch = next((i for i, e in enumerate(ends) if e < f0), None)
            if ch is None:
                ends.append(0)
                ch = len(ends) - 1
            st = se.strips.new_sound("%s %s" % (ev, os.path.basename(rel)), path, ch + 1, f0)
            if path in loaded:                 # share one packed sound per file
                dup = st.sound
                st.sound = loaded[path]
                if dup.users == 0:
                    bpy.data.sounds.remove(dup)
            else:
                loaded[path] = st.sound
            st.volume = SFX.get("volume", 1.0) * spec.get("volume", 1.0) * vol
            ends[ch] = st.frame_final_end
            n += 1
        for snd in bpy.data.sounds:
            snd.pack()
        ff = sc.render.ffmpeg
        ff.audio_codec = "AAC"
        ff.audio_bitrate = 192
        ff.audio_mixrate = 48000
        ff.audio_channels = "STEREO"
        return n

    # --- output -----------------------------------------------------------------
    def frame_of(self, t):
        """Authored seconds -> frame, with the topic's speed applied."""
        return 1.0 + t / self.speed * self.fps

    def finish(self, end=None, hold=1.6):
        """Bake every tween, set the frame range and render settings, save."""
        sc = self.scene
        n_keys = self.anim.bake(self.frame_of)
        end_t = end if end is not None else self.anim.end_time() + hold
        sc.frame_start = 1
        sc.frame_end = int(math.ceil(end_t / self.speed * self.fps))
        sc.render.fps = self.fps
        sc.render.engine = "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = RES_X, RES_Y
        sc.render.resolution_percentage = 100
        sc.render.film_transparent = False
        sc.view_settings.view_transform = "Standard"      # exact brand colours
        sc.view_settings.look = "None"
        sc.eevee.taa_render_samples = 32
        sc.eevee.taa_samples = 8
        sc.eevee.use_raytracing = False
        sc.display_settings.display_device = "sRGB"
        sc.eevee.use_shadows = False
        sc.render.use_compositing = False
        sc.render.image_settings.media_type = "VIDEO"
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.image_settings.color_mode = "RGB"
        ff = sc.render.ffmpeg
        ff.format = "MPEG4"
        ff.codec = "H264"
        ff.constant_rate_factor = "PERC_LOSSLESS"   # master quality; flat graphics stay small
        ff.gopsize = self.fps
        ff.audio_codec = "NONE"
        n_sfx = self._bake_sound()
        sc["hk_slug"] = self.slug
        sc["hk_title"] = self.title
        sc["hk_topic"] = TOPIC.get("name", "")
        sc["hk_speed"] = self.speed
        root = os.path.dirname(COMMON)
        out = self.opts["out"] or os.path.join(root, "build", TOPIC.get("name", "topic"), self.slug + ".blend")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        sc.render.filepath = os.path.join(root, "render", TOPIC.get("name", "topic"), self.slug + "_4k.mp4")
        sc.frame_current = sc.frame_end
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
        print("Clip: %s  (%s)" % (self.slug, self.title))
        print("  %.2f s at speed %g, %d frames @ %d fps, %d objects, %d keyframes, %d sounds"
              % (sc.frame_end / self.fps, self.speed, sc.frame_end, self.fps, len(bpy.data.objects), n_keys, n_sfx))
        print("Saved: " + out)


class Text(Shape):
    def swap(self, t, body, color=None, dur=0.35, dy=None, sfx="swap"):
        """Replace the text: the old one slides up and out, the new one comes
        in from below. Returns the new Text (in the same parent)."""
        clip = self.clip
        if sfx:
            clip.sfx(t, sfx)
        dy = self.size * 0.9 if dy is None else dy
        par = self.obj.parent
        x = clip.anim.value(self.obj, "location", 0)
        new = clip.text(body, x, self.cy, self.size, color or WHITE, self.align, self.weight,
                        z=self.obj.location.z, alpha=0.0, follow=self.follow)
        if par is not None:
            new.obj.parent = par
        grp = getattr(self, "group", None)
        if grp is not None and self in grp.kids:
            grp.kids[grp.kids.index(self)] = new
            new.group = grp
        base_y = clip.anim.value(self.obj, "location", 1)
        self.fade(t, 0.0, dur * 0.7)
        self.move(t, y=base_y + dy, dur=dur)
        new.obj.location.y = base_y - dy
        new.fade(t + dur * 0.15, 1.0, dur * 0.85)
        new.move(t, y=base_y, dur=dur, ease="out")
        return new


class Arrow(Item):
    """A Bezier stroke from p0 to p1 with a triangular head at p1.
    h0 / h1 are the handle offsets at each end (default: horizontal, a third
    of the way). draw() grows it from p0."""

    def __init__(self, clip, p0, p1, h0, h1, color, width, head, z, parent):
        dx = p1[0] - p0[0]
        if h0 is None:
            h0 = (dx / 2.2 if abs(dx) > 1e-3 else 0.0, 0.0 if abs(dx) > 1e-3 else (p1[1] - p0[1]) / 3)
        if h1 is None:
            h1 = (-dx / 2.2 if abs(dx) > 1e-3 else 0.0, 0.0 if abs(dx) > 1e-3 else -(p1[1] - p0[1]) / 3)
        # direction at the tip
        if math.hypot(*h1) > 1e-6:
            d = (-h1[0], -h1[1])
        else:
            d = (p1[0] - p0[0] - h0[0], p1[1] - p0[1] - h0[1])
        ln = math.hypot(*d) or 1.0
        d = (d[0] / ln, d[1] / ln)
        e = (p1[0] - d[0] * head * 0.8, p1[1] - d[1] * head * 0.8)   # the stroke stops under the head

        cu = bpy.data.curves.new(clip._name("arrow"), "CURVE")
        cu.dimensions = "3D"
        cu.resolution_u = 24
        cu.bevel_depth = width / 2
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
        cu.bevel_factor_mapping_start = "SPLINE"
        cu.bevel_factor_mapping_end = "SPLINE"
        cu.bevel_factor_end = 0.0
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(1)
        a, b = sp.bezier_points
        a.co = (p0[0], p0[1], 0.0)
        a.handle_left_type = a.handle_right_type = "FREE"
        a.handle_right = (p0[0] + h0[0], p0[1] + h0[1], 0.0)
        a.handle_left = (p0[0] - h0[0], p0[1] - h0[1], 0.0)
        b.co = (e[0], e[1], 0.0)
        b.handle_left_type = b.handle_right_type = "FREE"
        b.handle_left = (e[0] + h1[0], e[1] + h1[1], 0.0)
        b.handle_right = (e[0] - h1[0], e[1] - h1[1], 0.0)
        cu.materials.append(clip.m_tube)
        o = bpy.data.objects.new(cu.name, cu)
        clip.coll.objects.link(o)
        o.location = (0, 0, z)
        super().__init__(clip, o)
        self.curve = cu
        self.line = Shape(clip, o, color, 0.0)
        self.head = clip.tri(head, color, x=p1[0], y=p1[1], z=z + 0.01, deg=math.degrees(math.atan2(d[1], d[0])))
        self.head.obj.location.z = z + 0.01
        self.p0, self.p1 = p0, p1
        self.head_size = head
        if parent is not None:
            parent.add(self.line)
            parent.add(self.head)

    def leaves(self):
        return [self.line, self.head]

    def draw(self, t, dur=0.5, ease="inout", sfx="draw"):
        if sfx and self.head_size > 0:
            self.clip.sfx(t, sfx)
        self.line.fade(t, 1.0, 0.05)
        self.clip.anim.tween(self.curve, "bevel_factor_end", -1, t, t + dur, 1.0, ease)
        self.head.set_scale_now(0.2)
        self.head.fade(t + dur * 0.75, 1.0, 0.12)
        self.head.scale(t + dur * 0.75, 1.0, 0.3, "back")
        return self

    def fade(self, t, a, dur=0.35, ease="out"):
        self.line.fade(t, a, dur, ease)
        self.head.fade(t, a, dur, ease)
        return self

    def tint(self, t, hex_color, dur=0.3, ease="out"):
        self.line.tint(t, hex_color, dur, ease)
        self.head.tint(t, hex_color, dur, ease)
        return self

    def unwind(self, t, dur=0.35, ease="inout"):
        """Retract from the start toward the head, then vanish."""
        self.clip.anim.tween(self.curve, "bevel_factor_start", -1, t, t + dur, 1.0, ease)
        self.head.fade(t + dur * 0.7, 0.0, 0.15)
        self.line.fade(t + dur, 0.0, 0.05)
        return self


# ---------------------------------------------------------------------------
# Table: a panel with a title, a header row and rows that can be added,
# changed, struck through or removed.
# ---------------------------------------------------------------------------
class Table:
    def __init__(self, clip, x, y, cols, capacity=4, size=0.26, row_h=0.46, title=None, note=None,
                 pad=0.17, name="Table"):
        """(x, y) is the top-left corner of the panel. cols: list of
        (header, width in characters, align)."""
        self.clip, self.size, self.row_h, self.pad = clip, size, row_h, pad
        cw = clip.ADV * size
        self.cols = []
        cx = 0.0
        for name_, wch, align in cols:
            w = wch * cw + 2 * pad
            self.cols.append({"name": name_, "x": cx, "w": w, "align": align})
            cx += w
        self.W = cx
        self.head_h = row_h * 0.95
        self.capacity = capacity
        self.H = self.head_h + capacity * row_h + 0.1
        self.g = Group(clip, x, y, Z_PANEL, name=clip._name(name))
        self.x0, self.y0 = x, y
        self.panel = clip.box(self.W, self.H, PANEL, LINE, 0.025, x=self.W / 2, y=-self.H / 2, z=0.0, parent=self.g, radius=0.1)
        self.g.add(self.panel)
        self.title = self.note = None
        if title:
            self.title = clip.text(title, 0.02, 0.33, size * 1.05, WHITE, weight="bold", parent=self.g, z=0.2)
            if note:
                self.note = clip.text(note, 0.02 + (len(title) + 1) * clip.ADV * size * 1.05, 0.33, size * 0.85, MUTED,
                                      weight="regular", parent=self.g, z=0.2)
        self.header = []
        for c in self.cols:
            self.header.append(clip.text(c["name"], self._cell_x(c), -self.head_h / 2, size * 0.86, MUTED,
                                         c["align"], "medium", z=0.2, parent=self.g))
        self.sep = clip.bar(self.W - 0.1, 0.018, LINE, x=0.05, y=-self.head_h, z=0.15, parent=self.g)
        self.rows = {}          # key -> row dict
        self.order = []         # keys by slot

    def _cell_x(self, c):
        if c["align"] == "left":
            return c["x"] + self.pad
        if c["align"] == "right":
            return c["x"] + c["w"] - self.pad
        return c["x"] + c["w"] / 2

    def col_index(self, col):
        if isinstance(col, int):
            return col
        for i, c in enumerate(self.cols):
            if c["name"] == col:
                return i
        raise KeyError(col)

    def slot_y(self, slot):
        return -self.head_h - self.row_h * (slot + 0.5) - 0.04

    # world-space anchors (for arrows) ----------------------------------------
    def row_left(self, key, slot=None, dx=0.0):
        s = self.order.index(key) if slot is None else slot
        return (self.x0 + dx, self.y0 + self.slot_y(s))

    def row_right(self, key, slot=None, dx=0.0):
        s = self.order.index(key) if slot is None else slot
        return (self.x0 + self.W + dx, self.y0 + self.slot_y(s))

    def cell(self, key, col, side="center", slot=None):
        c = self.cols[self.col_index(col)]
        s = self.order.index(key) if slot is None else slot
        x = {"left": c["x"], "right": c["x"] + c["w"], "center": c["x"] + c["w"] / 2}[side]
        return (self.x0 + x, self.y0 + self.slot_y(s))

    # building -----------------------------------------------------------------
    def show(self, t, dur=0.4):
        """Fade in the panel, title, header and every row that exists now."""
        self.clip.sfx(t, "appear")
        self.panel.show(t, dur)
        for s in [self.title, self.note, self.sep] + self.header:
            if s is not None:
                s.show(t + 0.08, dur)
        for i, k in enumerate(self.order):
            r = self.rows.get(k)
            if r is None:
                continue
            for c in r["cells"]:
                c.show(t + 0.15 + 0.05 * i, dur)
        return self

    def add(self, key, values, t=None, slot=None, color=WHITE, colors=None, flash=True, dur=0.45):
        """Add a row. Without t it exists from the start (shown by show()).
        With t it slides in at slot (rows below it move down)."""
        clip = self.clip
        slot = len(self.order) if slot is None else slot
        if t is not None:
            for k in self.order[slot:]:
                if k in self.rows:
                    self.rows[k]["g"].move(t, y=self.slot_y(self.order.index(k) + 1), dur=0.35, ease="out")
        self.order.insert(slot, key)
        rg = Group(clip, 0.0, self.slot_y(slot), 0.3, parent=self.g, name=clip._name("row %s" % (key,)))
        self.g.kids.append(rg)
        hl = clip.rect(self.W - 0.08, self.row_h * 0.86, RED, x=0.04, y=0.0, z=0.0, parent=rg, anchor="left",
                       radius=0.05, follow=False)
        cells = []
        for i, (c, v) in enumerate(zip(self.cols, values)):
            col_color = (colors[i] if colors and colors[i] else color)
            cells.append(clip.text(str(v), self._cell_x(c), 0.0, self.size, col_color, c["align"], "medium",
                                   z=0.1, parent=rg))
        strike = clip.bar(self.W - 2 * self.pad + 0.1, 0.03, MUTED, x=self.pad - 0.05, y=0.0, z=0.25, parent=rg,
                          follow=False)
        strike.obj.scale.x = 0.001
        row = {"g": rg, "hl": hl, "cells": cells, "strike": strike, "values": [str(v) for v in values]}
        self.rows[key] = row
        if t is not None:
            clip.sfx(t, "row")
            y = rg.obj.location.y
            for cobj in cells:
                cobj.fade(t + 0.05, 1.0, dur * 0.7)
            rg.obj.location.x = -0.35
            rg.move(t, x=0.0, dur=dur, ease="out")
            if flash:
                self.flash(t, key)
        return row

    def flash(self, t, key, color=RED, a=0.085, hold=0.9, dur=0.25):
        r = self.rows[key]
        r["hl"].tint(t, color, 0.01)
        r["hl"].fade(t, a, dur)
        if hold is not None:
            r["hl"].fade(t + dur + hold, 0.0, 0.5)
        return self

    def mark(self, t, key, color=RED, a=0.075, dur=0.25):
        """Highlight a row and keep it highlighted (until unmark)."""
        self.clip.sfx(t, "mark")
        return self.flash(t, key, color, a, None, dur)

    def unmark(self, t, key, dur=0.4):
        self.rows[key]["hl"].fade(t, 0.0, dur)
        return self

    def set(self, t, key, col, value, color=RED, settle=None):
        """Change one cell (flip animation). The new value is drawn in color;
        with settle=seconds it goes back to white after that long."""
        r = self.rows[key]
        i = self.col_index(col)
        old = r["cells"][i]
        new = old.swap(t, str(value), color)
        r["cells"][i] = new
        r["values"][i] = str(value)
        if settle is not None:
            new.tint(t + settle, WHITE, 0.5)
        return new

    def tint_row(self, t, key, color, dur=0.35, cols=None):
        r = self.rows[key]
        for i, c in enumerate(r["cells"]):
            if cols is None or i in [self.col_index(x) for x in cols]:
                c.tint(t, color, dur)
        return self

    def strike(self, t, key, color=MUTED, dur=0.4):
        r = self.rows[key]
        self.clip.sfx(t, "strike")
        r["strike"].tint(t, color, 0.01)
        r["strike"].fade(t, 1.0, 0.05)
        r["strike"].scale_x(t, 1.0, dur, "inout")
        return self

    def remove(self, t, key, dur=0.35, close_gap=True):
        r = self.rows[key]
        slot = self.order.index(key)
        self.clip.sfx(t, "vanish")
        for c in r["cells"]:
            c.fade(t, 0.0, dur)
        if self.clip.anim.value(r["strike"].obj, "color", 3) > 0:
            r["strike"].fade(t, 0.0, dur)
        if self.clip.anim.value(r["hl"].obj, "color", 3) > 0:
            r["hl"].fade(t, 0.0, dur)
        r["g"].move(t, x=0.3, dur=dur, ease="in")
        self.order.remove(key)
        if close_gap:
            for k in self.order[slot:]:
                if k in self.rows:
                    self.rows[k]["g"].move(t + dur * 0.6, y=self.slot_y(self.order.index(k)), dur=0.4, ease="out")
        else:
            self.order.insert(slot, "__gap_%s" % (key,))
        return self


# ---------------------------------------------------------------------------
# Sound map
# ---------------------------------------------------------------------------
with open(os.path.join(SFX_DIR, "sfx.json")) as _f:
    SFX = json.load(_f)
