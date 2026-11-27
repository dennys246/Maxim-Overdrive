# Wire integrity review, delta round: the A-world encoding check and its reader

The first round is [encoding_check_wire.md](encoding_check_wire.md). This section was moved here verbatim by the author, unchanged.

## Delta round

**Scope:** the uncommitted fold: a new `checkfile.py`, and rewritten `encoding_check.py` and `read_encoding_check.py`.
**Ran** (on copies of `<scratchpad>/ec_smoke2`, under `<scratchpad>/review_ec_wire/delta/`): the reader with
`--run stage2=` the committed `stage2/` output. 3 cells joined; the replay equals the run's recorded medians for all
three, which are unsaturated (for example `centre:world` 0.2872/0.6 at 0.70 and 0.1223/0.6875 at 0.85). I then
mutated one thing per copy, listed below. The full run now carries the new code's hashes. Its `check.json` triggers
hashes equal the committed files'.

| # | Status | Read from the tree |
|---|---|---|
| SF1 | **fixed** | `check_cell` refuses a replay that differs from the run cell's `ideal` medians. Mutation: one miss changed by 0.0001 was refused. Maxim's modules under test are hashed (`maxim_version`). The run's listing is the join's source of indices, through `r2.load_cells` / `r3.load_planned`. Verified for Stage 2 only; the Stage 3 outputs aren't here. Residual: NIT 5. |
| SF2 | **fixed** | `checkfile.read_cells` refused a duplicate (`stage2_3.old.json`), a misnamed file, a `.tmp` and a `.DS_Store`. Names are `file_name(plan, index)`, so two files can't hold one cell. Residual: NIT 6. |
| SF3 | **fixed** | A reading whose `triggers.json` says `partial: true` was refused without `--partial`, and listed as missing with it. A full check against a partial reading now reads under `--partial`. Residual: NIT 7. |
| SF4 | **fixed** | `version` is in `check.json`, the cells and `attribution.json`; version 2 was refused. `checkfile`'s docstring holds the key sets, one owner. `attribution.csv` stays unversioned; no program reads it. |
| N1 | **fixed** | Written once, atomically; a differing later `check.json` is refused. The reader refuses cells whose code differs from `check.json`'s (mutation: refused). |
| N2 | **fixed** | `stage3` records the path and sha256; the run's listing ties the indices (SF1). |
| N3 | **fixed** | Mutation: dropping `place` was refused ("doesn't name every setting"). |
| N4 | **open** | Not changed, the author's choice. Its effect has changed: a killed shard's `.tmp` now stops every read until someone removes it (loud, NIT 6). |

### New findings

**NIT 5: an empty or partial `replay` passes the tie** (`read_encoding_check.py::check_cell`). The loop runs over
the check's own `replay` keys. **Verified:** `replay: {}` plus a flipped `meets_band` read `row3_offline: passes`,
rc 0. The producer always writes both thresholds, so this needs a producer bug or an edit. SF1's guard rests on it,
though. Requiring the key set to equal `REPLAY_THRESHOLDS` (unverified) would close it.

**NIT 6: the stray rule also refuses a live shard's `.tmp` and Finder's `.DS_Store`** (`checkfile.py::read_cells`).
A `--partial` read while the run is in progress fails if a shard is inside its write, which is a short window. On
this Mac, opening `cells/` in Finder can leave `.DS_Store`, which also stops the read. Both are loud. The cost is a
retry or a manual delete, not a wrong read.

**NIT 7: completeness is still counted over check cells and reading rows, not the run's A-world cells**
(`read_encoding_check.py::_join_plan`, `for index in sorted(set(mine) | set(readings))`). **Verified:** a
`reading.csv` cut to the 3 checked rows, beside a `triggers.json` saying `partial: false`, gave "0 missing",
`partial: false`. No producer writes that pair; it takes a hand edit or a stale copy. The run's cells, now loaded,
could close it (unverified).

**Delta counts:** 4 SHOULD-FIX fixed; NIT 1 to 3 fixed, NIT 4 open; 3 new NITs. No BLOCKER.

## Second delta

**Scope:** the uncommitted fold of NIT 5 and NIT 7, `checkfile.create`, the per-cell `plans` field, and the replay's
p10 and p90. **Ran:** I copied `<scratchpad>/ec_smoke3` (3 Stage 2 cells) to `<scratchpad>/review_ec_wire/delta2/`
and read it with `--run stage2=` the committed `stage2/` output. 3 joined, 79 missing, rc 0: every replay
percentile equals the run's recorded column. I then mutated one thing per copy. The full run in progress carries
today's hashes of `checkfile.py` and `encoding_check.py`, and its cells carry `plans` and the six-column replay, so
it is on this code.

| # | Status | Read from the tree |
|---|---|---|
| NIT 5 | **fixed** | `check_cell` requires the replay's thresholds to be exactly `REPLAY_THRESHOLDS`, and each threshold's keys to be exactly the rate and percentile columns. Mutations: an empty replay and an extra threshold were refused ("isn't at (0.7, 0.85)"); `miss_p90` + 0.0001 was refused ("streams aren't the run's"). |
| NIT 6 | **open** | Not changed, the author's choice. Loud; costs a retry or a delete. |
| NIT 7 | **fixed** | `_join_plan` iterates over the union of check cells, reading rows and the run's finished A-world cells. A `reading.csv` cut to the 3 checked rows, beside `partial: false`, gave 79 missing and was refused without `--partial`. The run's unfinished cells aren't counted, but a run in progress makes its reader's output `partial`, so that case is refused too. |
| NIT 4 | **open** | Unchanged (from the first delta). |

**New code, checked:**
- **`checkfile.create`.** It writes a temp file of its own pid, then calls `os.link`, which raises `FileExistsError`
  if the name exists, and unlinks the temp file either way. A second shard therefore reads a complete `check.json`,
  never a half-written one. The temp file sits in `<out>/`, which no reader globs.
- **Per-cell `plans`.** `load_check` refuses a cell whose `(code, maxim, plans)` differ from `check.json`'s.
  Mutations: foreign `plans` and a changed Maxim module hash were refused.
- **The replay's percentiles.** `_replayed` rounds with `np.nanpercentile` to 4 places, as `stage2.summarize`
  writes the run's columns. The exact equality held on all 3 cells.

### New finding

**NIT 8: the cell format changed shape under the same `version: 1`** (`checkfile.py::VERSION`). Between the first
fold and this one, cells gained `plans`, and the replay moved from `{false_match, miss}` to six percentile columns.
`VERSION` stayed 1. **Verified:** the first fold's smoke output (`ec_smoke2`, version 1) fails in the reader with a
bare `KeyError: 'plans'`, not with the version refusal. A cell with `plans` deleted fails the same way. That is
loud, and no such file is committed: the full run is on this code. But the project rule is that a format change
which breaks an old file needs a migration or a version bump. A bump to 2 (unverified) would make the refusal the
stated one.

**Second delta counts:** NIT 5 and NIT 7 fixed; NIT 4 and NIT 6 open; 1 new NIT. No BLOCKER and no SHOULD-FIX open.

## Author note on NIT 8 (author's position; the status is the reviewer's or the owner's)

The author declines the version bump. The project rule asks for a migration or a bump when a format change breaks
an old file that stays committed; no file of this format had been committed before its first commit, so no
committed file breaks. The earlier shapes exist only as scratch smoke outputs from before that commit. A bump now
would change `checkfile.py`'s hash and restart the full run for no file it protects. From the first commit on,
any change of shape bumps `checkfile.VERSION`.
