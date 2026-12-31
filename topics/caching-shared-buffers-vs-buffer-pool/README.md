# Caching: PostgreSQL's shared buffers and InnoDB's buffer pool

Animation clips for the video version of [Caching: PostgreSQL's shared buffers and InnoDB's buffer pool](https://www.jayeshkarli.dev/blog/caching-shared-buffers-vs-buffer-pool).
Rules for every clip: [AGENTS.md](../../AGENTS.md).

```bash
./build.sh caching-shared-buffers-vs-buffer-pool              # build every clip's scene
./render.sh stills caching-shared-buffers-vs-buffer-pool      # review stills  -> render/caching-shared-buffers-vs-buffer-pool/stills/
./render.sh preview caching-shared-buffers-vs-buffer-pool     # 960x540 drafts -> render/caching-shared-buffers-vs-buffer-pool/preview/
./render.sh 4k caching-shared-buffers-vs-buffer-pool 03       # final 4K       -> render/caching-shared-buffers-vs-buffer-pool/03_..._4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long).

## Shot list

The model is the article's widget: a table of 12 pages, pages 1 to 3 are hot, six frames per engine, a scan ring of
2 frames, an old sublist of 2 of the 6. Frame contents, usage counts and list orders of 03, 08, 09, 10, 11 and 12 were
taken from a run of the widget's own code. Lengths are real (after speed).

| # | Clip | Article section | What it shows | Length |
|---|---|---|---|---|
| 01 | `01_page_read` | What a page read costs | Page 2 is in a frame: hit. Page 9 is not: it comes up from disk, and every frame is taken. Which page goes? | 28.6 s |
| 02 | `02_where_a_page_is` | Where each page can be | Query → cache → OS cache → disk, side by side. InnoDB goes past the OS cache (O_DIRECT). Page 7 ends up in memory twice, or once. | 27.3 s |
| 03 | `03_second_level` | ″ (case: page 7) | After a scan, page 7 is a miss in both. The OS cache still has it for PostgreSQL; InnoDB reads the disk. | 28.3 s |
| 04 | `04_clock_hits` | PostgreSQL: the clock sweep | The same hits in textbook LRU (pages move in a shared list) and in the clock (a usage count goes up, 5 at most). | 24.1 s |
| 05 | `05_clock_sweep` | ″ (figure) | The hand goes round: counts above 0 drop by one, the first frame at 0 is replaced. Pages 8 and 11 come in. | 28.6 s |
| 06 | `06_lru_midpoint` | InnoDB: the LRU list with a midpoint | One list splits into young and old. New pages enter at the midpoint, the tail is evicted, page 8 passes through. | 26.7 s |
| 07 | `07_old_to_young` | ″ | A time axis: reads within moments of the load don't count, a read after `innodb_old_blocks_time` moves page 8 to the head. | 27.1 s |
| 08 | `08_cache_pollution` | What a big scan does to each cache | `SELECT sum(balance)` through a cache with no defence: hot pages 3 → 0, then three misses. | 25.2 s |
| 09 | `09_scan_ring` | ″ (PostgreSQL's ring) | The scan takes two free frames as its ring and reuses them. The hot pages keep frames and counts. | 28.7 s |
| 10 | `10_scan_midpoint` | ″ (InnoDB's midpoint) | Scan pages enter at the midpoint and leave from the tail. The hot pages stay young. | 27.8 s |
| 11 | `11_ring_limit` | ″ (a second big scan) | Filling the ring needs the clock hand, which passes the hot pages twice: 2 → 1 → 0. A read brings a count back. | 28.5 s |
| 12 | `12_dirty_pages` | Dirty pages | An UPDATE changes the cached copy only. A dirty flag in PostgreSQL; a flag and the flush list in InnoDB. | 27.4 s |
| 13 | `13_dirty_eviction` | ″ | Evicting a clean page: 0 writes. A dirty one: log record, then the page, and only then is the frame free. | 28.7 s |
| 14 | `14_background_writers` | ″ (table) | Background writer and checkpointer; page cleaners from the LRU tail and from the flush list, oldest first. | 28.4 s |
| 15 | `15_frames_and_page_size` | Where each page can be / What competes for the frames | 128 MB fills up: 16,384 frames of 8 kB, 8,192 of 16 kB. One hot row holds a whole frame. | 25.4 s |
| 16 | `16_after_a_restart` | What else lives around the cache | InnoDB dumps the addresses of its hottest 25% and reloads them. Shared buffers start empty; `pg_prewarm` can reload. | 28.6 s |

`cacheview.py` has the widgets: `Page`, `Clock` (frames in a circle with the hand), `FrameRow`, `Lru` (young / old),
`PageRow` (disk, OS cache).

## Colours in this topic

- Green: a hot page (1 to 3), a hit, a good outcome.
- Red: the page being loaded or evicted right now, a miss, a count that dropped.
- Blue: the clock hand, the midpoint, the page addresses in InnoDB's dump file.
- Amber: a dirty page (the dot), and its older copy on disk.
- White outline around a frame: it belongs to the scan's ring.

## Simplifications

- 06, 07: the old sublist is 2 of 6 places, as in the widget. The label gives the real default, 3/8 of the list.
- 09, 10: while the scan reads pages 1 to 3, InnoDB's list is reordered and ends in the same order; only the hits are shown.
- 11: the clip stops at the end of the sweep for page 5. The rest of the second scan reuses the ring.
- 13: the length of the "query waits" bars shows the order of events, not measured times.

## Invented data

- 01: which pages are cached (4, 2, 7, 12, 5, 10) and wanted (2, 9).
- 04: the LRU order, and the counts before the three hits. They end at the counts of the article's figure.
- 05: the hand's start on page 7, and the wanted pages 8 and 11.
- 06, 07: the pages that come in (8, 11, 12); 07: the times of the reads, about 10 to 120 ms and 1,300 ms.
- 11: page 2 being read again after the scan.
- 12: the UPDATE statement and the balances 200 and 250 (from the heap article), where the widget says "update a row on page 2".
- 13: the page numbers 6, 9 and 8.
- 14: the dirty pages in shared buffers (2, 9, 1, 7). The flush list 5, 9, 2 is the article's.
- 16: eight frames per engine (so that 25% is two pages), what they hold, and which pages `pg_prewarm` loads.
