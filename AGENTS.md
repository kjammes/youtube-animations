# AGENTS.md: rules for making article animations

This repo turns blog articles from jayeshkarli.dev into short 4K 2D animation clips. The clips are cut into a
talking-head + screen-share YouTube video. Read this whole file before you add or change a clip. These rules
apply to every topic, the current ones and future ones. If a rule has to change, change it here, in the same
edit as the code.

## 1. Layout of the repo

```
AGENTS.md            this file (CLAUDE.md just includes it)
README.md            overview and commands, for humans
build.sh             ./build.sh <topic|all> [clip ...] [--no-sfx]     -> build/<topic>/<clip>.blend
render.sh            ./render.sh preview|4k|stills <topic> [clip ...] [--alpha] [--no-sfx]  -> render/<topic>/
new_topic.sh         ./new_topic.sh <name> "<title>" [article-url] [kicker]
common/              shared by every topic: never put topic-specific code here
  animkit.py         the toolkit: scene, palette, fonts, shapes, text, arrows, tweens, Table, sql, steps, sound
  run_clip.py        Blender entry point: sets sys.path, loads topic.json, runs a clip script
  render_settings.py render-time overrides (preview size, alpha, mute, WAV export)
  stills.py          PNG stills for review
  check.py           layout check (overlaps, text outside the frame or its box) + contact sheet
  dbviews.py         the accounts table as PostgreSQL (HeapView) and InnoDB (InnoView) store it, engines()
  lib.sh             topic/clip selection and stale-build checks for the shell scripts
  sfx/               CC0 sound files, sfx.json (event -> files, volume, debounce), CREDITS.md
templates/topic/     what new_topic.sh copies
topics/<topic>/      one folder per article / video
  topic.json         name, title, article URL, kicker, speed, fps
  README.md          shot list, real lengths, invented data, topic notes
  clips/NN_slug.py   one script per clip, numbered in article order
  <module>.py        optional topic widgets (e.g. search-trees/treeview.py), importable from clips
topics/_sfx-audition one clip that plays every sound event; topics starting with _ are skipped by "all"
build/, render/      generated, git-ignored. Never commit them, never edit a .blend by hand
```

- **Reusable vs topic-specific.** A widget that only makes sense for one article (fsm_bar) lives in that
  topic's folder. Move it into `common/` only once a second topic needs it, and keep its API generic when you
  do: general pieces go in `animkit.py`, the `accounts` tables of the database articles in `dbviews.py`. A change to `common/` affects every topic, so rebuild and check stills of at least one
  clip of each topic that uses what you changed.
- **New article:** `./new_topic.sh <name> "<title>" <url>`, read the article end to end, write the shot list
  in the topic README first (one idea per clip), then the clips.

## 2. Workflow (follow every time)

1. Edit `topics/<topic>/clips/NN_slug.py`.
2. `./build.sh <topic> NN`. A failure prints the Python error; `build/<topic>/NN_slug.build.log` has all of it.
   The summary line shows the real length, frames, keyframes and the number of sounds.
3. `./render.sh stills <topic> NN`, then **look at every PNG** in `render/<topic>/stills/`. For a specific
   moment: `blender -b build/<topic>/X.blend --python common/stills.py -- --out DIR --times 3.2,5.0`
   (authored seconds, see §4). Fix anything from the checklist in §8 and repeat.
   `blender -b build/<topic>/X.blend --python common/check.py -- --sheet DIR` steps through the whole clip,
   prints a `CHECK` line for every overlap, clipped text or arrow through a text that lasts, and tiles 6 stills
   into one contact sheet. Fix each finding, or know why it is on purpose.
4. `./render.sh preview <topic> NN` (960×540, ~30 s a clip) to check motion and sound together.
5. Only render 4K when the user asks for it: it takes ~0.75 s per frame on an M4, so ~10 min per clip at speed 0.5.
   `./render.sh 4k <topic> NN` writes `<clip>_4k.mp4` (with sound) plus `<clip>_sfx.wav` (sound alone).
   `--alpha` writes a ProRes 4444 `.mov` with a transparent background for overlays (~1.6 GB a clip).
6. Update the topic README: shot list row, real length, invented data.

`render.sh` rebuilds a clip automatically if its script, the topic's modules, `topic.json`, `common/*.py`
or `sfx.json` is newer than its `.blend`. Outputs are written to a temp file and only replace the old file
once every frame is there and the container is complete.

## 3. Visual rules

Look: the flat 2D style of `../intro-animation/build_flat.py`. Flat unlit shapes, orthographic camera, site
palette, SF Mono, dark dot grid. Nothing is hand-made: every clip is generated from its script.

- **Frame:** 16 × 9 units centred on the origin (x right, y up); 1 unit = 240 px at 4K. Usable area
  x ∈ [−7.4, 7.4], y ∈ [−4.3, 4.3]. Keep everything inside it.
- **Fixed zones** (do not put content in them):
  - Kicker (top left, automatic): `TOPIC  NN  title` at y 4.0.
  - SQL / command chip: `clip.sql(t, …)` at y 3.15.
  - Step captions: `clip.steps([...])` at y −3.95.
  - Main content goes in y ≈ −3.4 … 2.7.
- **Palette meaning** (constants in `animkit.py`; use them, never raw hex):

  | Constant | Meaning |
  |---|---|
  | `RED` (brand) | The thing changing right now / the focus / a problem. |
  | `GREEN` | Live, visible, success. |
  | `AMBER` | Dead or old but still taking space. |
  | `BLUE` | Pointers, references, redirects. |
  | `DIM` | Gone. |
  | `WHITE` | Main text. |
  | `MUTED` | Secondary text. |
  | `PANEL` / `LINE` | Boxes. |

  If a colour means something in a clip, it must mean the same thing in every clip of the topic.
- **PostgreSQL next to MySQL:** PostgreSQL is always on the left and runs first, InnoDB on the right. Use
  `engines()` for the headings. The engines are told apart by position and heading, never by colour.
- **Text:** SF Mono (packed into each .blend; PT Mono fallback).
  - Sizes: minimum 0.17 (≈ 41 px at 4K, still readable in a 1080p picture-in-picture). Body 0.19–0.24, headings 0.28–0.34, hero words up to 0.9.
  - One short line per note. If it needs two lines, the clip is doing too much.
  - Glyphs that render: `→ ← ↑ ↓ ✓ × · … ≈ ≠`.
  - Glyphs that do NOT render: `⟶` and emoji such as 🔒. Check stills whenever you use a new symbol.
- **Highlights:** blending is in linear space, so translucent fills look stronger than their alpha suggests.
  - Row and area highlights: alpha 0.06–0.09. `Table.flash` / `mark` defaults are right.
  - Translucent boxes: alpha ≤ 0.1.
- **Arrows:** use one at a time and keep paths simple. Fade or `unwind()` an arrow once it has made its point.
  If arrows cross or pile up, show a numbered order instead (see postgres-heap 12).
- **Nothing overlaps** unless one item is a callout on top of the other on purpose. Fade old notes, pills
  and arrows before new ones land in the same place.
- **Real content:** use the article's own example (tables, names, values, commands, output) so that the
  clip matches what is on the screen share.

## 4. Timing rules

- **Author at normal speed.** Every `t` in a clip script is authored seconds. The topic's
  `topic.json` `"speed"` scales the whole timeline at bake time, sounds included (`0.5` = half speed, twice
  as long). Never compensate for speed inside a clip. `stills.py --times` also takes authored seconds.
- **Length:** 10–14 s authored per clip (20–28 s real at speed 0.5). One idea per clip; split a longer one.
- **Start on the empty dot grid** and have the first content in within 0.5 s authored, so the clip cuts in
  cleanly. **End on a held final frame:** `clip.finish(hold=2.0)` (1.6–2.4 s), which can be frozen or dissolved.
- **Pacing:** a new step caption every 1.5–2.5 s authored. Inside a step, stagger items by 0.05–0.15 s rather
  than having everything appear at once. Most moves take 0.3–0.7 s; nothing important takes under 0.2 s.
- **Tweens on one property must be authored in time order.** An overlap stops the build with
  `overlapping tween on <object>.<property> …`. Fix the times; do not catch the error.
- `Item.x` / `.y` return where the item is at the **end** of the tweens authored so far. Capture positions
  *before* moving things that should end up where others were (see postgres-heap 04).
- `Text.swap` replaces text in place; use it for counters and changing values instead of stacking new texts.

## 5. Sound rules

- **Only CC0 / public-domain files**, stored in `common/sfx/<pack>/` with their licence file, and listed in
  `common/sfx/CREDITS.md`. They currently come from Kenney's *Interface Sounds* and *UI Audio* packs. Prefer
  another Kenney pack (kenney.nl/assets, category Audio) before anything else; never synthesize sounds or use
  files with attribution or non-commercial terms.
- **Use events, never files.** Clips say what happens (`clip.sfx(t, "whoosh")`, `pop(t, sfx="confirm")`);
  `common/sfx/sfx.json` maps events to files, volume and `min_gap` (debounce, in real seconds). To change how
  something sounds everywhere, edit sfx.json. To add an event, add it to sfx.json *and* the table below.
- **Automatic sounds:**

  | Call | Event |
  |---|---|
  | `pop()` | `pop` |
  | `clip.sql` | `appear` + `type` per character |
  | `steps` captions | `step` |
  | `note` | `note` |
  | `Text.swap` | `swap` |
  | `Arrow.draw` (with a head) | `draw` |
  | `Table.show` | `appear` |
  | `Table.add` (animated) | `row` |
  | `Table.mark` | `mark` |
  | `Table.strike` | `strike` |
  | `Table.remove` | `vanish` |

  `rise()`, `fade()`, `move()`, `tint()` and `clip.line` are silent.
- **Add by hand**, only where something happens:

  | Event | Use for |
  |---|---|
  | `whoosh` | A big move (a group slides, things regroup or compact). |
  | `tick` | Each step of a scanner or counter. |
  | `confirm` | A good outcome pill (`pop(t, sfx="confirm")`). |
  | `error` | A bad outcome or limit (`pop(t, sfx="error")`). |

  Silence one with `sfx=None`.
- **Restraint:** sounds sit under a voice-over. No music, no sound on every tiny tint, at most ~3 distinct
  events in any half second. The debounce takes care of bursts (staggered pops, typing).
- After changing sfx.json: `./build.sh _sfx-audition && ./render.sh preview _sfx-audition` and listen.
- `./build.sh <topic> --no-sfx` / `./render.sh … --no-sfx` produce silent versions.

## 6. Accuracy rules

- Show only what the article states. Do not add internals the article doesn't mention, even if they are
  true; in postgres-heap, for example, `pd_lower` / `pd_upper` are not shown.
- Any data you invent (an extra row, a name, a TID, a timing) must be plausible and listed under "Invented data" in
  the topic README.
- Each clip's docstring names the article section it illustrates.

## 7. Blender gotchas (5.3)

- Blender: `/Applications/Blender.app/Contents/MacOS/Blender` (override with `BLENDER=`). Build in the
  background with `--factory-startup`; never rely on user prefs.
- Actions are layered. To reach fcurves, use `bpy_extras.anim_utils.action_get_channelbag_for_slot(action, slot)`.
  `animkit.Animator.bake` already does this.
- One material reads Object Info → Color/Alpha, so `obj.color` RGBA drives colour and opacity for everything
  (`surface_render_method="BLENDED"`, no transparency overlap). Arrows are bevelled curves with a backface-culled
  material; `bevel_factor_end` animates the draw-on.
- View transform Standard, so brand hex colours come out exact. EEVEE, 32 TAA samples at 4K.
- Sound strips: `sequence_editor.strips.new_sound(...)`. Sounds are packed, one datablock per file. Audio is
  AAC 192 kbps 48 kHz stereo inside the MP4 / MOV.
- Video: H.264 MP4, CRF "perceptually lossless". Alpha: ProRes 4444 QuickTime, `film_transparent`, the BG
  collection hidden.
- Some settings are read-only in 5.3 (e.g. `frame_duration`). Don't set them in check scripts.
- `"row %s" % key` breaks when the key is a tuple; write `% (key,)`.

## 8. Review checklist (before saying a clip is done)

- [ ] Build passes; the length in the summary line is 10–14 s × 1/speed.
- [ ] `common/check.py` has no unexplained findings.
- [ ] Stills checked at every step: no text outside the frame, nothing overlapping by accident, no leftover
      arrows or notes from an earlier step, no missing glyphs (empty boxes).
- [ ] The first still (t ≈ 0) is the empty grid plus the kicker; the last frame holds the conclusion.
- [ ] Colours follow §3; text ≥ 0.17.
- [ ] The preview plays with sound; nothing too loud or too busy; the important moments have a sound.
- [ ] Facts match the article; invented data is listed in the topic README; the shot list row is up to date.
