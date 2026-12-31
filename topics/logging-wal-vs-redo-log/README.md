# Write-ahead log vs redo log: 4K 2D animation clips

Animation clips for the video version of [Write-ahead log vs redo log: PostgreSQL and MySQL side by side](https://www.jayeshkarli.dev/blog/logging-wal-vs-redo-log).
Rules for every clip: [AGENTS.md](../../AGENTS.md). Shared code: [common/](../../common).

```bash
./build.sh logging-wal-vs-redo-log              # build every clip's scene
./render.sh stills logging-wal-vs-redo-log      # review stills  -> render/logging-wal-vs-redo-log/stills/
./render.sh preview logging-wal-vs-redo-log     # 960x540 drafts -> render/logging-wal-vs-redo-log/preview/
./render.sh 4k logging-wal-vs-redo-log 03       # final 4K       -> render/logging-wal-vs-redo-log/03_..._4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long).

## Shot list

The data is the article's running example: `accounts` with `atom eve`, `invincible` and `omni-man`, the update of id 2
(transaction 751) and the insert of `rex splode` (752). Records and LSNs are those of the article's widget, which
starts at LSN 1000. Lengths are real (after speed).

| # | Clip | Article section | What it shows | Length |
|---|---|---|---|---|
| 01 | `01_not_on_disk` | A change in memory is not a change on disk | The page changes in memory only, the client is told "committed", the power fails, and the disk still has balance 200. | 28.0 s |
| 02 | `02_write_ahead_rule` | Log first, page later (the figure) | Three numbered moves: change + log record in memory, log flushed at COMMIT, page written later. Commit waits for 2, never for 3. | 26.8 s |
| 03 | `03_why_a_log` | Log first, page later | Ten changes: ten records in one sequential write, against four pages scattered over the file, each written once. | 27.5 s |
| 04 | `04_lsn` | Log sequence numbers | The end of the log, the page LSN and the flushed LSN. "May the page go to disk?" is one comparison: 1680 against 1000, then against 1712. | 27.9 s |
| 05 | `05_log_record` | What a log record holds | The parts of a WAL record and of an InnoDB redo record, physical and logical. The record is applied to its page. One record against a mini-transaction. | 27.7 s |
| 06 | `06_one_update` | Insert and update | The same UPDATE: one `Heap / HOT_UPDATE` record (1680) against two mini-transactions (1048, 1128). Nothing is on disk yet. | 27.9 s |
| 07 | `07_commit_is_a_flush` | Commit is a log flush | A commit record, a flush in both engines, then the client's answer. The pages stay dirty: no-force. | 25.6 s |
| 08 | `08_durability_settings` | Commit is a log flush (the settings table) | Six commits with the default and with the weaker setting. The power fails: 0 against 2 lost, and the log is still in order. | 26.7 s |
| 09 | `09_group_commit` | Group commit (the figure) | T1, T2 and T3 with three fsyncs in a row, then with one shared fsync. | 23.8 s |
| 10 | `10_write_page_early` | Writing pages: the rule at work | The page is at 1776, the log is flushed to 1712: wait, flush the log, write. An uncommitted row is now on disk (steal). | 26.5 s |
| 11 | `11_checkpoint` | Checkpoints (the figure) | A checkpoint writes the page and moves the start point. After a crash: not needed, replayed, lost. | 27.9 s |
| 12 | `12_two_checkpoints` | Checkpoints (the table) | The same growing log twice: PostgreSQL's checkpoint jumps once its pages are written, InnoDB's follows the oldest dirty page. | 25.1 s |
| 13 | `13_where_old_log_goes` | Checkpoints ("Where old log goes") | Segment files are recycled to the end of the row. In InnoDB's ring the write position catches up with the checkpoint, and writers wait. | 27.7 s |
| 14 | `14_torn_pages` | Torn pages | A page write is cut in half. It is repaired from the full page image in the WAL, or from the doublewrite buffer. | 27.3 s |
| 15 | `15_crash_recovery` | Crash recovery | Redo reads three InnoDB records and compares each with the page LSN: apply, skip, apply. A second run skips everything. | 27.9 s |
| 16 | `16_uncommitted_changes` | Uncommitted changes | Rex Splode's row reached disk but never committed. PostgreSQL leaves it invisible, InnoDB rolls it back. Both read the same rows. | 26.2 s |

## Files

`logview.py` has the widgets every clip uses: `LogStrip` (the log with its flushed and checkpoint marks), `Page` (a
page with its LSN and a dirty / clean pill), `regions` (in memory / on disk), `fly` (a copy travels) and `crash`.

## Colours in this topic

- **Red**: exists only in memory, so a crash loses it (log records not flushed, dirty pages); also the problem in a
  clip (records without a commit in 16) and the logical part of a record in 05.
- **Green**: on disk, durable, or a check that passes.
- **Grey**: log before the checkpoint, no longer needed.
- **Blue**: LSNs and the checkpoint mark; the physical part of a record in 05.
- **Amber**: an old copy on disk, a dead tuple, a recycled file.

Log records are drawn wide enough for their label, not to scale.

## Invented data

The widget's LSNs and record sizes are themselves made up, as the article says. Not in the article or its widget:

- 03: the page numbers, the ten changes and their order.
- 08: the six commits and the moments of the flushes and of the crash.
- 11: the unflushed insert at the end (LSN 2584; 64 bytes, the widget's size for an insert).
- 12: the number of records, and how far InnoDB's checkpoint trails (four records).
- 13: the file numbers, how full they are, and the positions on the ring.
- 15: the PRIMARY page reached disk before the crash and the undo page did not. In the widget this state comes from its
  torn page case, after the doublewrite copy is restored.

Simplified:

- 07 shows the row's current balance only. In the heap page that is a second tuple, as in 06, and InnoDB's undo page is
  left out.
- 16 leaves out the undo page entries of transaction 751, which has committed.
