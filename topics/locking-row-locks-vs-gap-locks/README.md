# Locking: row locks and gap locks in PostgreSQL and MySQL

Animation clips for the video version of [Locking: row locks and gap locks in PostgreSQL and MySQL](https://www.jayeshkarli.dev/blog/locking-row-locks-vs-gap-locks).
16 clips of 23 to 28 seconds (at speed 0.5), one idea each, in article order.
Rules for every clip: [AGENTS.md](../../AGENTS.md).

```bash
./build.sh locking-row-locks-vs-gap-locks              # build every clip's scene
./render.sh stills locking-row-locks-vs-gap-locks      # review stills  -> render/locking-row-locks-vs-gap-locks/stills/
./render.sh preview locking-row-locks-vs-gap-locks     # 960x540 drafts -> render/locking-row-locks-vs-gap-locks/preview/
./render.sh 4k locking-row-locks-vs-gap-locks 03       # final 4K       -> render/locking-row-locks-vs-gap-locks/03_..._4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long).

## Shot list

The data is the article's `accounts` table with ids 1, 2, 3 and 6. Session A is transaction 751 (`balance - 50`),
session B is 752 (`balance + 30`). Lengths are real (after speed).

| # | Clip | Article section | What it shows | Length |
|---|---|---|---|---|
| 01 | `01_two_transactions_one_row` | What a lock is, and who it blocks | Shared locks of A, B and C sit on one row together. Then A takes an exclusive lock: two time tracks show A holding it past the end of its statement, and B waiting until A commits. | 26.7 s |
| 02 | `02_readers_dont_wait` | ″ / An update, then a read | A has changed 200 to 150 and not committed. B's plain `SELECT` finds the old tuple in the heap, or follows the roll pointer to the undo log. Both read 200, no wait. | 25.9 s |
| 03 | `03_pg_lock_in_the_row` | PostgreSQL: the lock is in the row | `FOR UPDATE` writes 751 into `xmax` with the "lock only" bit. Then a million rows: a grid of tuples is written one by one, entries in a table of row locks stay at 0. | 26.3 s |
| 04 | `04_pg_waits_on_transaction` | ″ (How a waiter waits, `pg_locks`) | B finds `xmax = 751` and asks the lock manager for a ShareLock on transaction 751. A's commit removes its ExclusiveLock, and B wakes. | 28.1 s |
| 05 | `05_innodb_lock_system` | InnoDB: the lock is on an index record | The record says nothing about a lock. An entry in the lock system names index, record bitmap and mode. B's entry waits behind it and is granted when A commits. | 28.1 s |
| 06 | `06_four_innodb_locks` | ″ (the four kinds) | On the line 1, 2, 3, 6: record lock, gap lock, next-key lock, each shown on the index and then dropped into its own row. Id 4's insert intention bounces off a held gap. | 26.2 s |
| 07 | `07_two_updates_defaults` | Two updates of one row | Default levels side by side. B waits, then PostgreSQL re-checks the new version and InnoDB takes the newest row. Both end at 180. | 27.6 s |
| 08 | `08_two_updates_repeatable_read` | ″ | The same at REPEATABLE READ: `could not serialize access due to concurrent update` in PostgreSQL, 180 in InnoDB. | 27.5 s |
| 09 | `09_two_answers` | An update, then a read | InnoDB, REPEATABLE READ: plain read 200, locking read waits and returns 150, plain read 200 again, in one transaction. | 28.1 s |
| 10 | `10_secondary_index` | Locking through a secondary index | `WHERE owner = 'invincible' FOR UPDATE`: PostgreSQL locks the tuple only, InnoDB the `idx_owner` entry with the gap before it and the `PRIMARY` record. B comes by primary key and waits in both. | 26.3 s |
| 11 | `11_phantom` | Ranges and gaps | READ COMMITTED, both databases: A locks 2 and 3, B inserts id 4 into the range, and A's second read has three rows. | 26.6 s |
| 12 | `12_next_key_locks` | ″ | InnoDB, REPEATABLE READ: the scan puts next-key locks on 2, 3 and 6. B's insert intention waits on gap (3, 6) until A commits. | 27.9 s |
| 13 | `13_snapshot_hides_phantom` | ″ | PostgreSQL, REPEATABLE READ: A's snapshot is copied off the table. B inserts id 4 at once, and A still reads two rows. | 26.9 s |
| 14 | `14_deadlock_cycle` | Deadlocks | A holds row 1 and wants row 2, B holds row 2 and wants row 1. The arrows close into a cycle. | 26.5 s |
| 15 | `15_deadlock_detection` | ″ (the table) | InnoDB checks at once and rolls back the cheapest. PostgreSQL's timer runs to `deadlock_timeout` (1 s), then the checking session aborts itself. | 23.2 s |
| 16 | `16_nowait_skip_locked` | Waiting, and not waiting | Three workers and a jobs table: `FOR UPDATE` makes them wait, `NOWAIT` gives an error at once, `SKIP LOCKED` gives each a different job. | 26.8 s |

## Colours in this topic

The same as on the site's lock maps, in every clip:

- **Green:** a lock that is held or granted (also `xmax` while its transaction runs), and a good outcome.
- **Amber:** a request that waits. Nothing else is amber here: old row versions are grey instead.
- **Red:** an error, a deadlock, or a phantom. A value that just changed flashes white, not red.
- **Blue:** pointers (`roll_ptr`, index to row), and what a plain read or a snapshot sees.
- Sessions A and B have a letter and no colour. With one engine on screen they are two panels side by side;
  with both engines they are two full-width lines, because left and right then mean PostgreSQL and InnoDB.

## Files

`lockview.py` holds the widgets: `Lane` and `Strip` (a session's typed statements with a waiting state), `LockTag`
(padlock, session, mode), `LockList` (lock system, lock manager), `IndexLine` and `Span` (records, gaps and the locks on them).

## Invented data

Everything on screen that is not in the article (values, names, TIDs) is listed here.

- robot's balance 600, the TIDs `(0,4)` for robot and `(0,5)`, `(0,6)` for the new versions of id 2 (02, 04, 07, 08, 10).
- xmin / trx_id 750 for InnoDB's rows and the undo record names `U1`, `U2` (as in the site's row store widget).
- 01: session C, and the moments on the time tracks.
- 05: the bitmap drawn as `0 1 0 0` over records 1, 2, 3, 6.
- 03: the statement `SELECT * FROM accounts FOR UPDATE` for the million rows. One square stands for many tuples.
- 15: how many rows A and B changed and locked (5 and 2). The article only says InnoDB compares them.
- 16: the `jobs` table, its statement, seven jobs and workers W1 to W3.
- Short answers such as `holds the lock`, `at once`, `awake` and `2 rows` stand in for the servers' own messages.
