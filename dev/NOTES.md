# Sudoku Blitz entry v3 — DLX (Algorithm X, flat arrays)

Dancing-links exact cover over the 324-constraint Sudoku matrix,
rebuilt from scratch — a genuinely different algorithm from v2's
hidden-single bitwise sweep + MRV + trail undo.

## Design

- Static matrix built once at import: node 0 = root, headers 1..324,
  data nodes 325..3240 (729 rows x 4). No per-puzzle rebuild.
- Min-size column choice (MRV over all 324 columns); forced moves
  (size-1 columns) drained iteratively in-frame, guesses only on s > 1.
- cover/uncover inlined into `_search` (hot path).
- Matrix restored per puzzle by slice assignment from pristine copies
  (`_L0.._S0`) instead of ~324 uncover calls.

## Measured (VM, py3.12, interleaved subprocess, median CPU, 9 runs x 3)

| case | v2 | v3 (DLX) | verdict |
|---|---|---|---|
| p1-practice (88) | 72.2 / 70.3 / 77.3 ms | 116.6 / 118.8 / 120.2 ms | 1.62x slower |
| p2-hard (11) | 58.0 / 61.6 / 56.8 ms | 90.8 / 87.5 / 92.7 ms | 1.54x slower |
| p50 (11 hard + 39 fewest-clue p1) | 79.7 ms | 143.9 ms | 1.81x slower |

Ranges non-overlapping on both sets. **PASS BAR (20% faster than v2
on both p1 and p2): FAIL.** Harness 4/4 PASS, deterministic, ref_match
on all cases — the variant is correct, just slower.

## Why DLX loses in CPython

- Node count: p1 7.7 guess nodes/puzzle, p2 78.9 — backtracking is
  small on p1, so value ordering cannot save it.
- Per-placement cost dominates: ~56 placements/puzzle x 4 covers +
  unwinds, each unlink a Python-level loop. Bitmask propagation does
  the same pruning with C-speed int ops and far fewer placements.
- Min-size scan is essential (first-column choice: 35 s on p1).
- Optimizations applied, measured: forced-drain (16,850 -> 1,544
  search calls), inlined cover/uncover (~7%), slice restore (~15%
  on p1). Still ~1.6x behind v2.

## Conclusion

Flat-array DLX is a correct, genuinely different challenger but NOT a
resubmit candidate. Do not submit v3 unless the parallel variant also
fails and no better lever exists. The bitmask family (v2) remains the
live entry.
