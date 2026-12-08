# Sudoku Blitz entry v3 — DLX challenger

Algorithm X / dancing-links exact cover over the 324-constraint Sudoku
matrix, flat arrays, static matrix built once at import.

Status: built + benchmarked, **FAIL vs the 20%-faster bar** — correct
(harness 4/4 PASS) but ~1.6x slower than the live v2 entry on p1 and
p2. See `dev/NOTES.md` for the timings table. Not a submit candidate.
