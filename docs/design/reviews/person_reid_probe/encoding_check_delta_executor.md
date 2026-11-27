# Executor review, delta round: the A-world encoding check and its reader

The first round is [encoding_check_executor.md](encoding_check_executor.md). This section was moved here verbatim by the author, unchanged.

## Delta round

Read from the tree: the new `checkfile.py`, and `encoding_check.py` and `read_encoding_check.py` as rewritten (all
uncommitted). Runs wrote only under `<scratchpad>/review_ec_exec/`. The smoke output was copied, not edited. The
full run in progress was read only: its `check.json` carries the reviewed hashes (`encoding_check.py` `73530f5e…`,
`checkfile.py` `88353f1b…`).

### Status of the first round's findings

| Finding | Status | Read from the tree, and what I ran |
|---|---|---|
| S1 | fixed | `check_seed` replays L-online-ideal at 0.70 and 0.85 from the check's own stream-order `sim`, through `stage2.rates`, over the report seeds. `_replayed` rounds as `stage2.summarize` does (`nanpercentile` at 50, 4 places). `check_cell` compares the replay exactly with the run's recorded cell, read through `read_stage2`/`read_stage3`'s own loaders. **Verified:** the reader on a copy of the smoke output, with `--run stage2=<stage2 out>`, joined cells 3, 144 and 152 with no refusal. With the env-×0.9 drift mutation (`delta1.py drift`, cell 144), the check ran and the reader refused: "streams aren't the run's: at 0.7 {0.3, 0.45} vs {0.4, 0.55}". Not verified on Stage 3, whose run output isn't in this tree; the guard runs whenever the reader is given it. |
| N1 | fixed | `person_major` now asserts `person[order]` and `enc[order]` against person-major order, and that each encounter's frames are consecutive. **Verified:** `lexsort` replaced by stream order, and by encounter-major order: both aborted. |
| N2 | fixed | The import raises if `stage1.K != stage2.K` (`encoding_check.py` line 43). Read, not mutated. |
| N3 | fixed | `_embeddings` aborts on any all-zero embedding, and `none_frames` (with its "per cell" wording) is gone. **Verified:** one call's embedding zeroed (`delta1.py zero`) aborted with "1 all-zero embeddings". |
| N4 | fixed | `_meta` writes `check.json` once, through `checkfile.write` (atomic), and refuses a later process whose notes, code, Maxim or Stage 3 specs differ. Each triggers file's sha256 is recorded. **Verified:** a second run on the same directory with another `--stage3` was refused before any cell ran. Residual: see D2. |
| N5 | fixed | `maxim_version` records pymaxim's version and the sha256 of `similarity/encoder.py` and `similarity/ec.py`. `leader_labels` now indexes the same `u @ u.T` as `ideal_labels`, so the ulp difference is gone. |

### New findings in the diff

No BLOCKER and no SHOULD-FIX.

**D1. NIT. `encoding_check.py::_replayed` / `read_encoding_check.py::check_cell`: the replay is coarse at small P.**
The replay holds two medians at two thresholds. At P = 5, false-match is over 10 pairs and miss over 20 returns, so
the medians move in steps of 0.1 and 0.05. A drift that shifts the rates without moving any of the four medians
passes. The ×0.9 drift was caught at P = 5, and at P = 20 and above the steps are finer, so the guard is real but
not exhaustive.

**D2. NIT. `encoding_check.py::_meta`: two shards that start at the same moment can both find no `check.json`.**
The later write then wins silently. If their `--stage3` lists differ, nothing refuses it: the cell heads carry code
and Maxim versions but not the plans, and the reader compares only those with `check.json`. The window is the time
between `exists()` and `replace()`. Separately, the recorded Stage 3 path is the string as typed, so resuming from
another cwd or with another spelling is refused. That refusal is loud.

**D3. Informational. `checkfile.py::read_cells` refuses anything in `cells/` that isn't a cell file of its own name.**
That includes a killed process's `*.json.<pid>.tmp` and a Finder `.DS_Store`. It is loud and intended, but a killed
shard needs its `.tmp` removed by hand before the reader runs.

### Checked, no finding

- **P = 500 after the new layers:** 22.0 s for seed 0 (with its two checks) and 13.8 s for a report seed, with a
  3.10 GB peak RSS. That is about 12 minutes for cell 145.
- **`_ungained`:** it uses the call's own keys with `names="a"`, so suffixed names pass through as they are, and
  Stage 1's mirror is checked against Maxim on 6 frames of seed 0.
- **`attribute`:** it reads 0.85 at its first index, in GRID; FINE repeats that value.
- **`load_reading`:** it takes `partial` from `triggers.json` or `levels.json`, and a file without the key counts as
  partial. The recorded `stage2_read` has `partial: false`.
- **Refusals:** a check cell, run cell or reading row missing from any of the three is listed as missing, and
  refused without `--partial`. A stray check plan, or `--read` and `--run` naming different plans, is refused.
- **ruff:** `ruff check` and `ruff format --check` are clean on all three files.

## Second delta

Read from the tree (all three files uncommitted). Runs wrote only under `<scratchpad>/review_ec_exec/d3/`. The
smoke output `ec_smoke3` was copied, not edited, and the full run was read only.

**The coordinator's disclosure, checked.** The tree's `encoding_check.py` (`40f201ed…`) and `checkfile.py`
(`fdd97eb3…`) equal the hashes that `ec_smoke3/check.json` and the in-progress run's `check.json` both record.
Line 45 is the `startswith(("A-world (§3)", "A-world's centre"))` filter, and the guard after it requires two
matches. Importing the module finds exactly two, the §3 note and the A6 note.

### Status of the delta findings

| Finding | Status | Read from the tree, and what I ran |
|---|---|---|
| D1 | fixed | `_replayed` now writes the med, p10 and p90 of false-match and miss at 0.70 and 0.85, from `nanpercentile` rounded to 4 places as `stage2.summarize` writes them. `check_cell` requires exactly those keys at exactly those thresholds, and equality with the recorded columns. **Verified:** a genuine copy of `ec_smoke3` joined 3 cells. With cell 144's `miss_p90` at 0.85 raised by 0.05 and every median unchanged, it was refused. Residual, accepted: twelve numbers per cell are a fingerprint, not a proof, but a drift that moves none of them is now far narrower than one that moves no median. |
| D2 | fixed | `checkfile.create` writes a temp file and then `os.link`s it into place: it fails if the file exists, and removes the temp file either way. `_meta` compares on `FileExistsError`, so of two shards that start together, one writes and the other is checked. Each cell's head carries `plans`, and `load_check` refuses a cell whose `(code, maxim, plans)` differ from `check.json`'s. **Verified:** a second `create` on an existing file raised `FileExistsError`, the first file's content was kept and no `.tmp` was left. A cell with altered `plans` was refused. |
| D3 | rejected (reviewer) | It was informational, not a defect: refusing a stray file in `cells/` is the intended, loud behaviour. Unchanged, correctly. |

### New findings in the diff

**E1. NIT. `read_encoding_check.py` module docstring and `load_check`'s message are stale.**
- The docstring still says the replay is "L-online-ideal's median false-match and miss", but it now holds the med,
  p10 and p90.
- The refusal "cells from other code than check.json's" now also fires on differing `plans`, so a refusal caused by
  the plans reads as a code mismatch.

There is no BLOCKER and no SHOULD-FIX. ruff check and format are clean on all three files.
