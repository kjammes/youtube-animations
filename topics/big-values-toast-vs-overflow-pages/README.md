# Big values: PostgreSQL TOAST and InnoDB overflow pages

Animation clips for the video version of [Big values: PostgreSQL TOAST and InnoDB overflow pages](https://www.jayeshkarli.dev/blog/big-values-toast-vs-overflow-pages).
Rules for every clip: [AGENTS.md](../../AGENTS.md).

```bash
./build.sh big-values-toast-vs-overflow-pages              # build every clip's scene
./render.sh stills big-values-toast-vs-overflow-pages      # review stills  -> render/big-values-toast-vs-overflow-pages/stills/
./render.sh preview big-values-toast-vs-overflow-pages     # 960x540 drafts -> render/big-values-toast-vs-overflow-pages/preview/
./render.sh 4k big-values-toast-vs-overflow-pages 03       # final 4K       -> render/big-values-toast-vs-overflow-pages/03_..._4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long).

## Shot list

The row is the article's: id 2, `invincible`, balance 200, with a `notes` value of 200 B, 5 kB or 200 kB. Page
counts come from the article's own model (its widget): text compresses by a factor of three, only leaf pages count,
no caches. Lengths are real (after speed).

| # | Clip | Article section | What it shows | Length |
|---|---|---|---|---|
| 01 | `01_does_not_fit` | A value that does not fit | An 8 kB page, a 16 kB page and a 200 kB value, to scale by area: 25 pages or 12.5 pages. The row keeps a pointer. | 24.1 s |
| 02 | `02_two_ladders` | The same table, with a big column | One value grows from 200 B to 5 kB to 200 kB and climbs each engine's ladder: in line, compressed, out of line / in line, off page. | 27.2 s |
| 03 | `03_toast_threshold` | When a tuple counts as too big | The 2,032-byte line is a quarter of a page. 5 kB of text shrinks to 1.7 kB and stays; packed data does not shrink and moves out. | 28.6 s |
| 04 | `04_toast_chunks` | Chunks in a toast table | 200 kB of text → 66.7 kB → 34 chunks → 9 toast pages, with `chunk_id`, `chunk_seq` and the 18-byte pointer. | 27.4 s |
| 05 | `05_four_strategies` | Four strategies | PLAIN, EXTENDED, EXTERNAL and MAIN as two gates (compress? move out?). `ALTER TABLE` moves `notes` to EXTERNAL. | 28.2 s |
| 06 | `06_innodb_half_page` | Half a page | Two rows per leaf, so about 8,000 bytes a row. 5 kB is too big for PostgreSQL and fine here; 200 kB goes off page. | 27.0 s |
| 07 | `07_overflow_chain` | The chain of overflow pages | The value drains into 13 linked pages, a closer look at page 1, and 17 kB taking two pages. | 26.3 s |
| 08 | `08_row_formats` | Row formats | DYNAMIC keeps a pointer, COMPACT and REDUNDANT keep 768 bytes too, so a leaf holds far fewer rows. | 26.0 s |
| 09 | `09_select_id_vs_star` | Reading (both), Reading one row | `SELECT id`: 2 and 1 page reads. `SELECT *`: 12 and 14, page by page. | 28.3 s |
| 10 | `10_the_middle_is_worst` | Scanning, the table | `SELECT id` over 1,000 rows: 34 / 250 / 11 pages and 17 / 334 / 5. The page refills for each size. | 26.1 s |
| 11 | `11_select_star_scan` | Scanning, `SELECT *` | The same scan with every value: about 10,000, 27,000 and 13,000 page reads, one square per 100. | 26.8 s |
| 12 | `12_update_balance_out_of_line` | Updating, row 1 | PostgreSQL copies the pointer into a new tuple, InnoDB changes the row in place. 0 B of notes written in both. | 26.8 s |
| 13 | `13_update_balance_in_line` | Updating, row 2 | The same update with 5 kB in line, three times: PostgreSQL copies 1.7 kB each time, InnoDB 0 B. | 23.6 s |
| 14 | `14_update_notes` | Updating, row 3 | New chunks under `chunk_id` 41008 against a new chain. The old ones stay, undo keeps the old pointer. 11 and 15 pages written. | 25.5 s |
| 15 | `15_cleanup` | Cleaning up (both) | A long transaction holds VACUUM and purge back. Then the dead tuple and its chunks go, and the undo record and its chain. | 26.6 s |
| 16 | `16_index_a_big_column` | Indexes and big values | The whole column is refused (`ERROR 1170` in MySQL). `left(notes, 100)` and `notes(100)` work. | 27.6 s |
| 17 | `17_prefix_never_covers` | Indexes and big values | `LIKE 'invincible%'` finds the row in the prefix index, but the value still comes from PRIMARY and the chain. | 26.3 s |

## Topic notes

- `bigvalue.py` has the shared widgets: `Block` (a value that can grow, shrink and move), `Card` (a page), `Chain`
  (overflow pages), `Engines2` (row 2 in both engines, clips 12, 14 and 15), `rows_in`, `counter`, `acct_table`.
- Colours: a live value is green, an old one amber, a pointer blue, the small columns grey. Red is what is being read,
  written or refused right now.
- Scale: value and page sizes are to scale in 01 (area), 03, 06 (the 5 kB row), 08, 10 and 13. Clips 02 and 06
  (200 kB) say on screen that they are not.
- In 12, 14, 15 and 17 the chain runs from right to left, so that the pointer lands on page 1.

## Invented data

- 01: the "25" and "12.5" pages are 200 kB divided by 8 kB and 16 kB. The article gives 13 overflow pages.
- 03 and 06: the other rows in the pages (none are shown as real accounts).
- 03: the last chunk of 5 kB of packed data, 1,008 B (5,000 minus two chunks of 1,996). 04: the last chunk, 799 B, is the widget's.
- 08: rows are drawn with 60 B of small columns, as in the widget. The row counts are not shown as numbers.
- 13: the statement `balance = balance + 50` and running it three times (balances 250, 300, 350; 5 kB copied in total).
- 14: the new text is shown as `'…'`. `chunk_id` 41008 is the widget's; "chain 1" and "chain 2" are names for this clip.
- 17: what the notes of ids 1 and 3 start with.
