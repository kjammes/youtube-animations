# Binary search, B-trees and B+ trees

Animation clips for one video that covers three articles:

1. [Binary search](https://www.jayeshkarli.dev/blog/binary-search-visualized): clips 01–05
2. [B-trees](https://www.jayeshkarli.dev/blog/b-tree-visualized): clips 06–17
3. [B+ trees](https://www.jayeshkarli.dev/blog/b-plus-tree-visualized): clips 18–28

Rules for every clip: [AGENTS.md](../../AGENTS.md).

```bash
./build.sh search-trees              # build every clip's scene
./render.sh stills search-trees      # review stills  -> render/search-trees/stills/
./render.sh preview search-trees     # 960x540 drafts -> render/search-trees/preview/
./render.sh 4k search-trees 03       # final 4K       -> render/search-trees/03_the_code_4k.mp4
```

Speed: `topic.json` `"speed"` (0.5 = half speed, every clip twice as long). `topic.json` has room for one
article URL, so it names the first one.

## Shot list

The arrays and trees are the ones in the articles' widgets: 15 values for binary search, and the same 14 keys with
at most 3 per node for both trees. Lengths are real (after speed).

| # | Clip | Article section | What it shows | Length |
|---|---|---|---|---|
| 01 | `01_binary_search` | Binary search: The idea, How each step works | Find 51 in 15 sorted values: 41, 53, 49, 51. Half of what is left goes grey each time. At most 4 comparisons. | 24.0 s |
| 02 | `02_not_in_the_array` | Binary search: How each step works | Find 50: `lo` passes `hi`, nothing is left, `return -1` after 4 comparisons. | 24.7 s |
| 03 | `03_the_code` | Binary search: the Java method | The loop runs line by line next to the array it works on. Target 49, found at index 9. | 25.5 s |
| 04 | `04_midpoint_overflow` | Binary search: Why (lo + hi) >>> 1 | The sum of two large indexes passes the largest int and wraps to a negative midpoint. The unsigned shift gets it right. | 24.3 s |
| 05 | `05_thirty_comparisons` | Binary search: The idea, Why databases care | 1,000 values take 10 comparisons, a million 20, a billion 30. | 24.7 s |
| 06 | `06_disk_reads` | B-trees: Where binary search falls short | On disk each of the 30 jumps reads another page. A B-tree node keeps many sorted keys in one page. | 25.1 s |
| 07 | `07_btree_node` | B-trees: How a node is laid out | The keys 32 and 64 cut the number line into three ranges, with one child pointer each. k keys, k + 1 pointers. | 23.5 s |
| 08 | `08_btree_search` | B-trees: Searching | 50: three pages read, not found. 38: found in an internal node after two. | 25.1 s |
| 09 | `09_btree_insert_split` | B-trees: Inserting and splitting | 35 fits into its leaf. 44 makes 4 keys, so the leaf splits and 61 moves up. | 26.3 s |
| 10 | `10_split_cascade` | B-trees: Inserting and splitting | 22 splits a leaf, which overfills the parent, which splits too. The root has room. | 27.5 s |
| 11 | `11_root_split` | B-trees: Trees grow at the top | The root itself splits: 61 becomes a new root. 2 levels → 3, all leaves at one depth. | 27.3 s |
| 12 | `12_btree_delete` | B-trees: Deleting and merging | 61 just goes. 64 is a separator, so its predecessor 63 takes its place. | 26.7 s |
| 13 | `13_borrow` | B-trees: Deleting and merging | Delete 82: 74 can't move straight across, so 80 comes down and 74 goes up. | 26.3 s |
| 14 | `14_merge` | B-trees: Deleting and merging | Delete 39: no neighbour can lend, so 34 and the separator 38 become one leaf. | 26.3 s |
| 15 | `15_tree_shrinks` | B-trees: Trees shrink at the top | Delete 8: two merges in a row pull down the root's only key. 3 levels → 2. | 27.1 s |
| 16 | `16_lazy_rebalancing` | B-trees: end of Deleting and merging | InnoDB merges only below `MERGE_THRESHOLD` (50%). PostgreSQL only removes completely empty pages. | 26.2 s |
| 17 | `17_fan_out` | B-trees: Fan-out is the whole point | × 500 per level: four levels reach about 62 billion keys. 36 comparisons either way, but 4 disk reads. | 26.0 s |
| 18 | `18_bplus_two_changes` | B+ trees: Two small changes | The B-tree turns into a B+ tree: every key goes to a leaf, copies stay above, and the leaves get linked. | 27.5 s |
| 19 | `19_bplus_search` | B+ trees: Searching always ends at a leaf | Find 64: equal to the separator goes right, and the search ends in a leaf. One read per level. | 25.9 s |
| 20 | `20_separators_fit_more` | B+ trees: Searching always ends at a leaf | One internal page of each tree: a few keys with rows, or many bare separators. More children, and the upper levels fit in memory. | 24.9 s |
| 21 | `21_leaf_split_copies_up` | B+ trees: Splitting a leaf copies a key up | Insert 35: a copy of 34 goes up and 34 stays in its leaf. Then the parent splits, and 38 moves up. | 26.9 s |
| 22 | `22_keys_in_order` | B+ trees: Keys that arrive in order | 90, 91, 92 …: the textbook split leaves every leaf a third empty. Splitting at the right-hand edge fills the pages. | 27.1 s |
| 23 | `23_bplus_delete` | B+ trees: Deleting from a leaf | Delete 10: two leaves merge and the separator is dropped. Delete 39: 34 moves straight across and the separator follows. | 26.7 s |
| 24 | `24_separator_outlives` | B+ trees: Deleting from a leaf | Delete 64: it is gone from the leaves, but the root still says 64, and searches still work. | 26.7 s |
| 25 | `25_range_scan` | B+ trees: Range scans | 20 to 60: down once, then along the leaf chain until 61. 6 reads. | 26.8 s |
| 26 | `26_btree_range_walk` | B+ trees: Range scans | The same range in a plain B-tree: up and down, and the parent is visited 3 times. | 25.5 s |
| 27 | `27_order_by_limit` | B+ trees: Why ORDER BY on an indexed column is cheap | `ORDER BY id LIMIT 10` reads ten keys off the chain. No sort, and the last leaves are never read. | 24.3 s |
| 28 | `28_btree_vs_bplus` | B+ trees: B-tree or B+ tree? | Side by side: where keys live, point lookup, fan-out, range scan, who uses it. | 26.7 s |

`treeview.py` has the widgets: `ArrayView` (the array with lo / hi / mid), `TreeView` (a B-tree or B+ tree that
moves from one shape to the next with `goto()`), `Counter`, `Status`, `op()` and `code()`. `check_tree()` stops the
build if a tree breaks the key order.

## Colours in this topic

- Red: the search path, the key that is moving, a node being read.
- Amber: a node that is too full or too empty, and the first key past the end of a range.
- Green: found, a node that is fine again, a key inside the range.
- Blue: separators and leaf links in a B+ tree, child pointers in 07.

## Simplifications

- 06: only the first few of the 30 jumps are drawn, and the counter runs on to 30. This follows the article, which
  counts one page read per comparison. The last few comparisons would really fall inside one page.
- 20: 4 entries against 16 is schematic. The article gives no numbers there.
- 22: only the leaf level is drawn. The lower row fills each leaf completely, where the article says "almost full".
- 25: the leaf [8, 10] is counted as part of the way down. No key in it matches.

## Invented data

- 04: the two indexes, 1,500,000,000 and 2,000,000,000.
- 07: the keys in the three child nodes.
- 11: the starting tree, built from the left part of the widget's keys, so that one insert splits the root.
- 16: how full each page is (100%, 40%, 50%) and which entries are deleted.
- 26: the visit counter (7 visits), counted from the walk in the clip.
