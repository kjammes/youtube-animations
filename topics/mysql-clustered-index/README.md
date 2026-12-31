# How MySQL stores rows: the clustered index

Animation clips for the video version of [How MySQL stores rows: the clustered index](https://www.jayeshkarli.dev/blog/mysql-clustered-index).
Rules for every clip: [AGENTS.md](../../AGENTS.md).

```bash
./build.sh mysql-clustered-index              # build every clip's scene
./render.sh stills mysql-clustered-index      # review stills  -> render/mysql-clustered-index/stills/
./render.sh preview mysql-clustered-index     # 960x540 drafts -> render/mysql-clustered-index/preview/
./render.sh 4k mysql-clustered-index 03       # final 4K       -> render/mysql-clustered-index/03_..._4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long). Each clip runs 22 to 29 seconds and covers one idea.

## Shot list

The data is the running example of the article, the same `accounts` rows as in [postgres-heap](../postgres-heap):
`atom eve`, `invincible` and `omni-man` were written by transaction 750, the UPDATEs and the DELETE come after it.
Lengths are real (after speed).

| # | Clip | Article section | What it shows | Length |
|---|---|---|---|---|
| 01 | `01_rows_in_the_tree` | Where the rows go | PostgreSQL's index holds addresses into a heap. Then the heap is crossed out and each row drops into the leaf next to its key: **the tree is the table**. | 25.5 s |
| 02 | `02_clustered_index` | The table is a B+ tree | An internal page that only routes, three leaf pages with the rows, links both ways. `id = 4` takes one descent. | 24.5 s |
| 03 | `03_fan_out` | ″ (last paragraph) | Root, ≈ 1,000 internal pages, leaves with ≈ 150 rows each: three page reads for on the order of 100,000,000 rows. | 24.7 s |
| 04 | `04_which_key` | ″ (how InnoDB picks its key) | Three tables fall through the rules: PRIMARY KEY, first UNIQUE NOT NULL index, hidden 6-byte row ID (`GEN_CLUST_INDEX`). | 28.1 s |
| 05 | `05_page_layout` | Inside a page | The 16 kB page: 94 B of headers, infimum and supremum, records from the front, the page directory from the back, the 8 B trailer. | 25.7 s |
| 06 | `06_record_links` | Records: stored in arrival order, linked in key order | id 4 is written into the free space and two links change. No other record moves. | 27.7 s |
| 07 | `07_page_directory` | The page directory | Four slots over keys 1 to 10. Key 6: binary search the slots, then walk 4, 5, 6. | 27.1 s |
| 08 | `08_walk_backwards` | Walking backwards inside a page | The record before 7: no link back, so jump to the owner of the slot before (4) and walk forward to 6. | 26.8 s |
| 09 | `09_trailer` | The trailer | Left: a damaged page fails its checksum. Right: a crash halfway through a write leaves two different LSNs, a torn page. | 28.4 s |
| 10 | `10_hidden_columns` | Every row has two hidden columns | `DB_TRX_ID` and `DB_ROLL_PTR` appear on the row. The roll pointer leads to the older versions in the undo log, newest first. | 26.7 s |
| 11 | `11_insert` | Insert | id 5, then id 4, which lands between 3 and 5. One row in PRIMARY, one entry in `idx_owner`. | 27.3 s |
| 12 | `12_key_order` | Keys that arrive in order, and keys that do not | The same inserts with increasing and random keys: pages filled one after the other against splits in the middle. 520 and 723 pages. | 26.2 s |
| 13 | `13_update_in_place` | Update / What happens to the indexes (case 1) | `balance = 250`: undo record first, then the row changes in place. `idx_owner` is not touched. | 27.3 s |
| 14 | `14_update_indexed` | What happens to the indexes (case 2) | A new `owner`: the old `idx_owner` entry is delete-marked and a new one goes in. `idx_balance` has nothing to do. | 25.7 s |
| 15 | `15_update_primary_key` | ″ (case 3) | A new `id`: the row is delete-marked and inserted again at its new place, and every index entry is replaced. | 25.7 s |
| 16 | `16_old_read_view` | Seeing an old version | Session A's read view is older than the change, so it follows the roll pointer and keeps reading 250. | 28.3 s |
| 17 | `17_delete` | Delete | `DELETE … id = 3` sets a delete mark on the row and on its index entry. Nothing is removed. | 27.3 s |
| 18 | `18_purge` | Purge: cleaning up old versions | Purge works through the history list: the secondary index entry goes first, then the row. | 28.1 s |
| 19 | `19_file_size` | Warning: deleting rows does not shrink the file | 90% of the rows deleted and the file is still 21 MB. `OPTIMIZE TABLE` rebuilds it: 8 MB. | 26.4 s |
| 20 | `20_search` | Search | By primary key (one descent), through `idx_owner` (two descents), with a covering index (one again). | 27.8 s |
| 21 | `21_desc_limit` | Descending order with LIMIT | `ORDER BY id DESC LIMIT 14` starts at the right end, crosses one page boundary and stops at 27. | 23.6 s |
| 22 | `22_pk_in_every_index` | Every other index goes through the primary key | `idx_owner` with an INT and with a `CHAR(36)` UUID primary key: 278 and 686 leaf pages. | 22.4 s |
| 23 | `23_rows_move` | ″ / end of The trailer | A split moves omni-man's row to a new page. Its index entry still says 3, and a search for 3 finds the row. | 27.2 s |

Clips 02 to 04 and 13 to 15 follow on from each other, but each one also works alone.

## Notes

- **Colours:** red is what is changing or being searched right now, green is live, new or a good outcome, amber is
  delete-marked or an old version, blue is a pointer: page links, directory slots, roll pointers, a primary key
  stored in another index.
- **`cindex.py`** holds this topic's widgets: the small tree, the record cells, and `inno()`, which is `InnoView`
  from `common/dbviews.py` at a size that fills the frame. Its `sql()` is `clip.sql` with a `mysql>` prompt.

## Invented data

Not in the article; added so the animation has something to show:

- 01: the TIDs `(0,1)` to `(0,6)` and the order of the rows in the heap.
- 01, 02: robot's balance, 600 (the article only has robot's key and name).
- 02: the query `WHERE id = 4`.
- 03: "≈ 1,000,000 leaf pages" is worked out from 1,000 × 1,000. The number of boxes drawn is not to scale.
- 04: the tables `users` and `events`.
- 05, 06: how many records and slots are drawn, and infimum and supremum sitting right after the headers.
- 08: the query on keys 1 to 10.
- 09: the checksums `a41c9e02` and `5b07d3e8`, the LSNs 7210 and 7384.
- 10, 16: the transaction ids 751 and 752 and the undo labels U1 and U2.
- 11: the transaction ids 751 and 752.
- 12: the pages drawn come from a small simulation (5 against 7 pages) and stand for 520 against 723.
- 14, 15: the index `idx_balance`. 15: the statement `SET id = 7 WHERE id = 2` and the undo text "old row".
- 17, 18: the undo text "not deleted", the transactions 751 to 753 with U1 to U3, the history list going from 3 to 0.
- 19: one mark stands for 1,000 rows; which marks survive is made up.
- 22: the three UUIDs, one block for about 14 pages, and "about 2.5 times", worked out from 686 / 278.
- 23: the page numbers 4 and 9, and a page that is full with four rows.
