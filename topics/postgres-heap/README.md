# Postgres heap: 4K 2D animation clips

Short 4K (3840×2160, 30 fps) animations for the YouTube version of
[How PostgreSQL stores rows: the heap](https://www.jayeshkarli.dev/blog/postgres-heap).
Each clip runs 21 to 28 seconds (at speed 0.5) and covers one idea, so it can be cut into the
talking-head and screen-share video wherever that idea comes up.

Rules for every clip: [AGENTS.md](../../AGENTS.md). Shared code: [common/](../../common).

```bash
./build.sh postgres-heap                    # build every clip's scene (build/postgres-heap/*.blend), ~1.5 min
./render.sh preview postgres-heap           # 960x540 drafts with sound -> render/postgres-heap/preview/ (~8 min)
./render.sh 4k postgres-heap 07             # final 4K of one clip -> render/postgres-heap/07_update_hot_4k.mp4 (+ _sfx.wav)
./render.sh 4k postgres-heap                # final 4K of every clip (~2.5 h)
./render.sh 4k postgres-heap 07 --alpha     # transparent background (ProRes 4444 .mov) for overlays
./render.sh stills postgres-heap 07         # 6 PNG stills per clip -> render/postgres-heap/stills/
```

**Speed:** `topic.json` sets `"speed": 0.5`, so every clip plays at half speed and runs about twice as long as
authored (21–28 s). The clip scripts are written at normal speed; change `speed` and rebuild to retime them all.

---

## Shot list

The data is the article's running example. The `accounts` table holds
`atom eve`, `invincible` and `omni-man`, created by transaction 750. The
UPDATE is transaction 751 and the DELETE is 752, and the TIDs match the
article's `pageinspect` output.

| # | Clip | Article section | What it shows | Length (real) |
|---|---|---|---|---|
| 01 | `01_heap_not_a_heap` | Intro | A binary-heap tree gets crossed out ("not this one"). Rows drop into an unordered pile labelled **heap**. `SELECT amname FROM pg_am WHERE amtype = 't'` → `heap`. | 21.3 s |
| 02 | `02_table_to_pages` | Pages, line pointers and tuples | One file splits into 8 kB pages numbered from 0. The rows inside light up, and a new row lands on page 3 ("wherever there is room"). | 21.0 s |
| 03 | `03_page_layout` | ″ (the page diagram) | Inside page 0: a 24 B header, line pointers growing from the front and tuples from the back, with arrows from pointer to tuple. It fills fast until they meet: **full**. | 23.7 s |
| 04 | `04_tid_address` | ″ (TID / ctid) | `(0,2)` splits into page number and line pointer number. Tuple 1 goes away and the others slide (compaction). Only the pointer's offset changes, and the TID stays `(0,2)`. | 26.3 s |
| 05 | `05_tuple_header` | Every tuple is a version | A tuple opens into its ~23 B header (`xmin`, `xmax`, `t_ctid`) plus row data, with a callout for each. Then an UPDATE links it to its new version. | 23.7 s |
| 06 | `06_insert` | Insert | `INSERT … (4, 'cecil', 400)`: free space map → tuple at `(0,4)` with `xmin` set → an entry in **every** index. cecil sorts into the middle of the owner index, while the heap just appends. | 23.8 s |
| 07 | `07_update_hot` | Update + HOT | `UPDATE … balance = 250 WHERE id = 2`: new tuple `(0,4)` with xmin 751, old one gets xmax 751 and t_ctid `(0,4)`, HOT chain arrow, **0 index writes**, readers follow the chain. | 27.9 s |
| 08 | `08_update_indexed` | What happens to the indexes | `UPDATE … owner = 'mark grayson'`: not HOT, so both indexes get a new entry, even `accounts_pkey`. Old entries stay. **Write amplification.** | 26.2 s |
| 09 | `09_delete` | Delete | `DELETE … id = 3` only sets xmax = 752. "tuple stays · index entries stay · space not freed". | 24.9 s |
| 10 | `10_vacuum` | VACUUM | Scans for dead versions. lp 2 becomes a **redirect** to lp 4. Dead index entries for `(0,3)` are removed, lp 3 becomes **unused**, and the free space map grows. Ends on the `lp_flags` legend. | 27.0 s |
| 11 | `11_mvcc_snapshots` | Every tuple is a version / Update | A timeline (750 commits · A's snapshot · 751 commits · B's snapshot). Two reader cards check xmin/xmax: A sees 200, B sees 250. | 23.5 s |
| 12 | `12_seq_vs_index_scan` | Search 1 + 2 | A sequential scan sweeps 8 pages in order. An index scan does 6 heap fetches in random page order (numbered badges). "1,000 keys → 1,000 random reads". | 28.3 s |
| 13 | `13_bitmap_heap_scan` | Search 3 | TIDs collected into a bitmap, regrouped by page, then each page read once in file order: "7 rows · 4 page reads". | 22.3 s |
| 14 | `14_index_only_scan` | Search 4 | Each index entry checks the visibility map. All-visible pages answer from the index, and the recently changed page needs a heap fetch. `Heap Fetches: 2`. | 26.5 s |
| 15 | `15_fillfactor_hot` | Tip: leave room for HOT updates | Side by side: fillfactor 100, where the new version spills to page 1 (+1 entry per index, not HOT), and fillfactor 90, where it fits (HOT, no change). | 26.2 s |
| 16 | `16_bloat_vacuum_full` | Warning: VACUUM does not shrink the file | 48 pages, mostly dead → VACUUM frees them but the file is still 10 GB → only the tail is truncated (≈ 8.8 GB) → VACUUM FULL compacts it to ≈ 1.9 GB under an ACCESS EXCLUSIVE lock. | 25.5 s |

Every clip:

- **starts on the empty dot grid** and builds in within ~0.5 s, so it can cut in cleanly;
- **ends on a held final frame** of about 2 s, so you can freeze it while you keep talking or cross-dissolve out;
- has a small top-left label (`POSTGRES HEAP  07  UPDATE · the HOT case`) and numbered step captions at
  the bottom that pace the narration. Each step is a few seconds, so a voice-over line per step fits;
- has quiet CC0 sound effects (pops, typing, whooshes, ticks, a confirm/error chime on outcomes) and no
  music, because it plays under your voice. Render with `--no-sfx` for a silent version, or use the
  `_sfx.wav` that comes with each 4K render to mix the effects on their own track.

The 4K MP4s are full-frame, for cutaways. For picture-in-picture over the screen share, use
`--alpha`: you get a ProRes 4444 `.mov` with the dot grid removed and a transparent background, so only
the panels, text and arrows appear.

---

## Files

| File | What it is |
|---|---|
| `topic.json` | Title, article URL, kicker text, `speed` (0.5), fps. |
| `heapview.py` | `fsm_bar`, the free space map widget. It also re-exports `HeapView` (heap table + indexes, states, HOT chains) and `START_ROWS`, which live in `common/dbviews.py`. |
| `clips/NN_name.py` | One script per clip. Each reads as a timeline in authored seconds. |

Everything else (toolkit, sounds, build and render scripts) is shared, in [`common/`](../../common) and the repo root.

## Changing a clip

Each clip script is a timeline in seconds. For example, `clips/07_update_hot.py`:

```python
sql = clip.sql(0.9, "UPDATE accounts SET balance = 250 WHERE id = 2;")
t = sql.t_done + 0.25
clip.steps([(t, "find id 2 through the primary key"), (t + 1.5, "write a complete new tuple, xmin = 751"), ...])
hv.add_heap((4, 751, 0, "(0,4)", 2, "invincible", 250, "live"), t=t + 1.65)
hv.heap.set(t + 3.2, 2, "xmax", 751, RED, settle=1.6)
hv.chain(t + 3.8, 2, 4)
```

- **Slower or faster overall:** change `speed` in `topic.json`.
- **Retime one part:** move the times. Steps are offsets from `t`, so shifting one block moves
  everything after it.
- **Different values or names:** they are plain arguments (`START_ROWS` in `common/dbviews.py` is the
  starting table).
- **Timing mistakes are caught at build time.** Two animations of the same property that overlap stop
  the build with `overlapping tween on <object>.<property>`, which names the object and the times.

Each `.blend` is self-contained: the fonts are packed and all motion is baked to keyframes, so you can
open one in Blender and scrub it. Rebuild with `./build.sh postgres-heap` rather than editing the `.blend`, because a
build overwrites it.

## Notes

- **Font:** SF Mono, loaded from Terminal.app and packed into each `.blend`. Because SF Mono is
  Apple-licensed, keep the repo private if you commit the `.blend` files (they are git-ignored here).
  PT Mono is the fallback.
- **Colours:** exact flat brand colours (Standard view transform). Red is what is changing right now,
  green is live/visible, amber is dead/old, blue is pointers and redirects.
- **Speed and size** (M4): a preview takes ~30 s per clip. 4K takes ~0.75 s per frame, so ~10 min per clip
  and ~2.5 h for all 16; each MP4 is ~10 MB. A `--alpha` ProRes 4444 `.mov` takes ~5 min per clip and is
  ~1.6 GB.
- **Facts:** only what the article states is shown. Page-header field names such as `pd_lower` and
  `pd_upper` are not in the article and are not shown either.

## Invented data

Not in the article; added so the animation has something to show:

- 06: the inserted row `(4, 'cecil', 400)`, xmin 753.
- 08: the new owner `'mark grayson'`.
- 12, 13, 14: the index keys, TIDs and page numbers in the scan clips.
