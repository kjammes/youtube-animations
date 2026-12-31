# Heap vs clustered index: 4K 2D animation clips

Animation clips for the video version of
[Heap vs clustered index: PostgreSQL and MySQL side by side](https://www.jayeshkarli.dev/blog/heap-vs-clustered-index).
Rules for every clip: [AGENTS.md](../../AGENTS.md). Shared code: [common/](../../common).

```bash
./build.sh heap-vs-clustered-index              # build every clip's scene
./render.sh stills heap-vs-clustered-index 05   # review stills  -> render/heap-vs-clustered-index/stills/
./render.sh preview heap-vs-clustered-index     # 960x540 drafts -> render/heap-vs-clustered-index/preview/
./render.sh 4k heap-vs-clustered-index 05       # final 4K       -> render/heap-vs-clustered-index/05_..._4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long as authored).

## Shot list

PostgreSQL is always on the left and runs first, InnoDB is on the right. The data is the article's `accounts`
table: `atom eve`, `invincible` and `omni-man`, created by transaction 750. Every clip starts again from that
table (or says what happened before), and the next transaction is 751, as in the article's widget.

| # | Clip | Article section | What it shows | Length (real) |
|---|---|---|---|---|
| 01 | `01_one_question` | One question, two answers | Row 4 arrives. PostgreSQL skips the full heap page and uses one with room; InnoDB goes down the tree to the place between 3 and 5. Then what the other indexes point at. | 25.3 s |
| 02 | `02_index_entry` | What an index entry points at | TID `(0,2)` against primary key `2`. The row gets a new place in both: two stale TIDs and two new entries, against one entry that is still right. | 26.7 s |
| 03 | `03_insert_order` | Insert | Insert id 5, then id 4. The heap appends, InnoDB opens a gap. Index entries counted: 4 against 2. `SELECT *` order: 1 2 3 5 4 against 1 2 3 4 5. | 28.5 s |
| 04 | `04_random_keys` | Insert (random keys) | Keys 75, 11, 50: the heap appends, the clustered index hits another leaf each time and splits. Whole rows move, against keys and TIDs in `accounts_pkey`. 520 against 723 leaf pages. | 28.2 s |
| 05 | `05_update_not_indexed` | Update | `balance` of id 2 to 250: a full new tuple (HOT) against a change in place plus undo record U1. No index writes in either. | 26.8 s |
| 06 | `06_update_indexed` | Update | `owner` of id 2 to 'mark grayson': an entry in both indexes, `accounts_pkey` included, against `idx_owner` only. | 26.7 s |
| 07 | `07_five_indexes` | Update (index count) | A table with five indexes: 5 index writes against 1. For a column in no index: 0 (HOT, if the page has room) against 0. | 26.3 s |
| 08 | `08_update_primary_key` | Update (the primary key) | id 2 becomes 5: the usual work in PostgreSQL; in InnoDB the row moves and the secondary entry is replaced. | 25.8 s |
| 09 | `09_delete` | Delete | id 3: `xmax` only, against a delete mark on the row and on its secondary entry. An earlier transaction still reads the row, so nothing is freed. | 26.2 s |
| 10 | `10_read_primary_key` | Reading by primary key | id 2 after two updates: two index entries and two heap visits, against one search of the clustered index. | 26.8 s |
| 11 | `11_range_scan` | Reading by primary key (a range) | 8 rows of the range on 8 heap pages, against 2 neighbouring leaf pages. `CLUSTER` brings the heap down to 2, and an update moves a row away again. | 28.7 s |
| 12 | `12_read_other_index` | Reading by another index | A search by owner: one hop from the TID to the heap page, against a second descent through PRIMARY. | 26.9 s |
| 13 | `13_entry_size` | Reading by another index (entry size) | The primary key goes from INT to a CHAR(36) UUID: TID entries keep their size, InnoDB entries grow and reflow. 278 against 686 leaf pages. | 26.7 s |
| 14 | `14_cleanup` | Old versions and cleanup | After two updates and a delete: VACUUM scans the heap and cleans the indexes, purge follows the undo log to what it has to remove. | 28.5 s |
| 15 | `15_rollback` | Old versions and cleanup (rollback) | Three rows updated, then `ROLLBACK`: one "aborted" mark, against U3, U2, U1 undone one by one. | 28.4 s |
| 16 | `16_long_transaction` | Old versions and cleanup (long transaction) | One open session: dead tuples pile up in the heap, undo records in the undo log. Both are cleaned once it closes. | 27.2 s |
| 17 | `17_sorted_inserts` | The B+ trees underneath | Increasing keys fill and split pages three ways: textbook 50%, PostgreSQL 90%, InnoDB about 15/16 (it opens a new page and moves nothing). | 24.1 s |
| 18 | `18_merging` | The B+ trees underneath | The same two deletes: the textbook merges at once, InnoDB after purge and below 50%, PostgreSQL never; it removes only an empty page. | 26.5 s |
| 19 | `19_scoreboard` | Side by side / What each design is good at | Nine operations, the cheap side lights up. Ends on "neither is faster in general". | 26.4 s |

`sideview.py` holds what these clips share: the two stacked views, the work counter under each engine
(`Tally`), and pages with rows that can move (`PageBox`, `Chip`, `Fill`).

## Colours

The engines are told apart by position and heading, never by colour. In the counters, green is the cheap side of
the comparison and red is the work being done or the expensive side. Amber is an old version, a delete mark, or
page space that stays empty (17).

## Invented data

Everything on screen that is not in the article's text or its widget:

- 01, 02, 12: which row sits on which page, the root's separators, and TID `(1,3)`.
  The ids and owners up to 8 are the widget's.
- 02: the page split that moves rows 2 and 3.
- 03: the balances 500 and 400 (the widget uses id × 100).
- 04: the keys (8 to 81), four rows a page, and the page they land on. 520, 723 and 200,000 are the article's.
- 07: the names "index 2" to "index 5", and that the changed column is in index 3.
- 08: the new primary key value, 5.
- 11: the ids 996 to 1011, their places, four rows a page, and so the page counts 8, 2 and 3.
- 13: the ten sample entries. The TID, INT and CHAR(36) bars are to scale; the `owner` part is not.
- 15: the statement `balance = balance + 50` and its results.
- 16: eight rows, four rounds of updates and the counts up to 32 (one update per transaction).
- 17, 18: the page sizes and the keys 10 to 24.
