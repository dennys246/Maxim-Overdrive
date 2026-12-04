# Wire integrity review: Stage 2 reader, Stage 3 generator and Stage 3 reader (person re-ID probe)

**Scope:** `git diff 9f8f381..HEAD -- spikes/person_reid_probe/` (`read_stage2.py`, `stage3.py`, `read_stage3.py`) on `phase1/slice2-design` at e10215b. I read these for context: `stage2.py` (`Cell`, `cells`, `summarize`, `_selections`, `_verdict`, `_write_cell`, `_check_resumed`, `main`), `stage2/provenance.txt`, `stage3/triggers.json`, protocol §10's new text, and the five commit messages.

**What I ran** (all outputs are under `<scratchpad>/review_s3_wire/`):
- `read_stage2.py` on the 160 committed cells. Controls pass. It found 12 triggered levels.
- `stage3.py --estimate` twice: once on the committed `triggers.json` (352 cells, 11 reused, 141.2 h) and once on read_stage2's raw output (384 cells, 12 reused, 235.4 h).
- A real Stage 3 run: one person `p=5` level with `--shard 0/31`. One cell, 40.56 s, 50 seeds.
- `read_stage3.py --partial` on that output. 2 cells read (1 new, 1 reused); 30 reported missing.
- A mutation of `stage3_cells.json` (`units` changed on entry 0). It was refused, naming the field.
- Scripted checks:
  - every planned cell has a Stage 1 key and a counterpart;
  - no Stage 1 key has conflicting `row_fine` values;
  - `timing.jsonl` has no duplicates;
  - `stage2.py`, `stage1.py` and `population.py` at HEAD have the hashes in `provenance.txt` (all three match).

## Hop table

| Contract | Producer | Consumer | What the consumer gets |
|---|---|---|---|
| Stage 2 cell CSV (`cells/NNN_kind.csv`) | `stage2.summarize` + `_write_cell` (Python `str`: `True`/`False`, `0.05`/`0.0`, `None` written as `""`, rates `round(v, 4)` or `""` for NaN; written atomically through `.tmp`) | `read_stage2.load_cell`, `_layer` | Settings come back as strings, exactly as printed. Rates are parsed with `float`, and `""` becomes NaN (0 empty rate cells in the real data). The threshold 0.7 appears twice in the ideal grid; the reader refuses if its two rows' rates differ, and on the real data they agree. Bars are compared as `== "True"` (NIT 5). The settings columns are restated in `SETTINGS` (NIT 4). |
| `control_positive.json`, `control_floor.json` | `stage2._positive`, `_floor` | `read_stage2.check_controls`, reused by `read_stage3` | It reads `check_at_centre_pairs[*].passes` and `floor[*].passes`. A missing file raises (loud). Sound. |
| `stage1_selected.csv` | `stage1.py` | `read_stage2.load_stage1`, `reading_row` | Key: 6 strings, `kind == "main"`, first row per key. I checked that no key has two different `row_fine` values across its 5,639 main rows, and that all 352 planned Stage 3 keys are present. Values are `'1'` or `'3+'`. Sound. |
| `read_stage2` → `triggers.json` | `read_stage2.main` (value text taken from the oat kind, `str(v)`) | the hand-made `stage3/triggers.json` | The hand-made file equals read_stage2's output, minus world `p=500`, with person `p=500` moved last (verified). Its extra keys `from`, `ruling` and `not_run` are ignored by code, which is intended. |
| `stage3/triggers.json` → plan | hand-made | `stage3.plan`, `_value` | All 11 values round-trip through `_value` (`"4"` → 4, `"True"` → True, and so on). The shape is unchecked (SHOULD-FIX 2). |
| Stage 3 plan ↔ Stage 2 index (reuse) | `stage2.cells()`, in code | `stage3.reused` | 11 reused cells, each mapped to the right oat cell (indices 132–154, and 135 for `p=500`). For `e=0` and `e=20` the oat cell wins over the identical `shipped` cell, as the docstring says. |
| `stage3_cells.json` | `stage3.main` (`asdict`, then JSON) | `read_stage3.load_planned` (`_as_csv`) | JSON round-trips to the same strings Stage 2 prints (`0.0`, `0.1`, `true` → `"True"`, `null` → `""`). Verified on a real cell and on a reused Stage 2 cell. A settings mismatch is refused, and so are two files for one index. |
| Stage 3 cell CSV | `stage2._write_cell`, called from `stage3.main` | `read_stage3`, through `r2.load_cell` | Same format as Stage 2. A real cell read back correctly: reading 5, counterpart 4. |
| Stage 2 cross cells → counterparts | Stage 2 CSV | `read_stage3.counterparts`, `counterpart_of` | Keyed on all 15 settings strings. All 352 planned cells resolve. Unpaired cells are possible in principle but not refused (NIT 7). |
| `timing.jsonl` | `stage2.main` | `stage3.estimate` | 160 lines, unique indices, all with 50 seeds and 14 thresholds. The match is on Python values (`True`, `0.0`) from JSON; sound. The estimate is at Stage 2's load (SHOULD-FIX 3). |
| Code provenance (`provenance.txt`, written by an out-of-tree launcher) | Stage 2 launcher on the mini | none in Stage 3 | Stage 3 writes nothing, and `read_stage3` checks nothing (SHOULD-FIX 1). |
| `read_stage3` `reading.csv`, `levels.json` | `read_stage3.main` | nothing in the tree yet (a results write-up) | NIT 6 (columns from the source file). |

## Findings

### SHOULD-FIX 1: Stage 3 records no code provenance, and `read_stage3` mixes code versions without noticing
**`stage3.py::main`, `read_stage3.py::load_planned`.**

Stage 3's levels and comparisons pair cells from three sources:
- new Stage 3 cells, produced by whatever `stage2.py`, `stage1.py` and `population.py` and whatever Maxim are present when `stage3.py` runs;
- 11 reused Stage 2 cells;
- 352 Stage 2 counterparts, produced by the code whose hashes `stage2/provenance.txt` records (`stage2.py` 398dfa65…, Maxim 0dd412e4).

**Failure scenario:** someone edits `stage2.py` (a selection rule, a rate definition) before or during Stage 3. Stage 3's cells then come from the new pipeline while their counterparts and the reused cells come from the old one. `read_stage3` reports `counterpart_to_level` changes and `shipped_score_delta` that are partly code changes, and nothing in the output says so. Stage 2's provenance was written by hand on the mini (`provenance.txt`, `guard_shard1.sh`); `stage3.py` writes neither hashes nor the Maxim commit, and `_check_resumed` checks only the grid.

**Today:** no live defect. The three hashes at HEAD equal `provenance.txt`'s (verified with `shasum -a 256`).

**Fix (unverified):** `stage3.py` writes the sha256 of `stage1.py`, `stage2.py`, `stage3.py` and `population.py`, plus the Maxim commit, into its output. `read_stage3` refuses when the hashes it shares with Stage 2 differ from `stage2/provenance.txt`.

### SHOULD-FIX 2: the triggers hop accepts any shape, and `read_stage2` accepts an incomplete Stage 2
**`stage3.py::plan`, `stage3.py::main`, `read_stage2.py::main`, `read_stage2.py::one_at_a_time`.**

`triggers.json` is now edited by hand, and its consumer checks nothing beyond a `KeyError` or `ValueError`:
- **Unknown arm:** `{"arm": "Person", ...}` silently plans 32 A-world cells (`base = CENTRE if arm == "person" else WORLD_CENTRE`). Shown: `plan([{'arm':'Person','factor':'n','value':'4'}])` gives `arm='world'`.
- **Crossed factor as a level:** `factor: "ranges"` overrides the cross after it is built, and dedup quietly collapses the level to 16 cells. Shown: 16 cells, all `loose`.
- **`cells_read` ignored:** `stage3.py` doesn't read it, and `read_stage2` doesn't refuse a partial Stage 2. With the centre file absent, `one_at_a_time` hits `continue` and every level of that arm drops out of `triggered`. A partial oat set just means fewer triggers, and the only sign is the `cells_read` count. The d745e86 commit planned Stage 3 from such a partial read (140 cells, "224 distinct cells").
- **No format version** on either `triggers.json`.

**Today:** no live defect. The committed file is correct; it equals read_stage2's 160-cell output minus the ruled-out level.

**Fix (unverified):**
- `stage3.plan` refuses an arm outside `{person, world}`, refuses a factor that is in `CROSS` or not a one-at-a-time factor, and refuses a level that is its arm's centre value.
- `read_stage2` refuses unless every index 0..159 is present, or at least the two centres.

### SHOULD-FIX 3 (claims): the "94 process-hours" that the ruling rests on is a loaded-machine figure, and §10 drops that qualifier
**protocol §10 ("Ruling after Stage 2"), `stage3.py::estimate`.**

§10 says Stage 3 "came to 235 process-hours" and A-world's `P = 500` is "about 94 process-hours". I reproduced both: 235.4 h, and 235.4 − 141.2 = 94.2 h. The figures are consistent with the code.

`stage3.py`'s docstring correctly says the estimate is "for that load" (4–5 processes sharing the mini). §10 doesn't. My one real cell (person `p=5` at the centre's mechanisms, physical units) ran in **40.56 s** alone. `estimate()` gives **156.6 s** for the same cell, 3.9× more.

**Caveat:** this is one cell, on this Mac, not the mini, so it doesn't establish the mini's unloaded speed. It does show that the number the owner ruled on may overstate single-process cost by several times.

**Fix:** §10 should say "at Stage 2's load", and the owner should see the 40.6 s against 156.6 s measurement before treating the drop as forced by cost.

### NIT 4: `read_stage2.SETTINGS` restates `stage2.Cell`'s fields
**`read_stage2.py::SETTINGS`.** The 15 names match `Cell` today. But if `Cell` gains a field:
- `load_cell` silently ignores it;
- `read_stage3`'s settings check doesn't compare it, so a reused Stage 2 file could pass for a planned cell that differs in that field;
- `paired` groups cells that differ in it.

This is one contract with two owners. A cheap guard: refuse a cell file whose header has columns between `kind` and `layer` other than `SETTINGS`.

### NIT 5: a bar column that isn't the string `"True"` reads False instead of being refused
**`read_stage2.py::_layer`.** `first[f"{b}_{name}"] == "True"`. The writer emits Python bools, and `np.bool_` prints the same, so this is sound today. A drift to `"true"`, `"1"` or `""` would silently make every cell fail its band, giving row 3. Refusing values outside `{"True", "False"}` costs one line.

### NIT 6: `read_stage3`'s `reading.csv` carries the source file's `index` and `kind`
**`read_stage3.py::read`.** `row |= {... **r2.reading_row(cell, stage1)}` puts `index` and `kind` from the file. For the 11 reused cells that is Stage 2's index and its `oat:*` kind (real output: `index 134, kind oat:p=5`), while the new cells carry `s3:p=5`. Columns `stage3_index`, `reused_stage2_index` and `factor`/`value` disambiguate, but anyone grouping `reading.csv` by `kind` splits each level into two. Renaming the two columns, or overriding `kind` with the plan's, would remove the trap.

### NIT 7: unpaired cells are listed but don't refuse
**`read_stage3.py::_levels`.** A cell with no counterpart is listed under `unpaired`, and the run exits 0. I verified all 352 planned cells have counterparts, so it is latent. Since every planned cell should pair by construction, a refusal (as for settings mismatches) is the consistent choice.

### NIT 8: the stress levels' reading is fixed by Stage 1 before they run
**`read_stage2.py::row_of`, as `read_stage3` uses it.** Stage 1 reads `stress=True` as row 1 at every ranges × sigma_w combination (verified: `['1','1','1','1']`). So all 64 `s3:stress=True` cells (both arms, about 9.1 h estimated) will read row 1 whatever Stage 3 measures; only `shipped_score_delta` carries information. Person `n=4` at loose / 0.4 likewise reads row 1. This follows §7 as written; I raise it so nobody reads those levels' `readings` as a Stage 3 result.

### NIT 9: smaller latent edges
- `stage3.py::main` resumes a cell on its file name and grid alone, without its settings. If the plan changes, a stale file can be skipped as done. `read_stage3`'s settings check catches it later, so only compute is at risk.
- `stage3.py` takes `stage2_out` but uses it only for `--estimate`. A run never checks that the reused Stage 2 files exist or that Stage 2's controls passed; that waits until read time.
- `read_stage2.load_cell` takes the index as `int(path.name[:3])`, which breaks at 1,000 cells. The plan is 352.
- `read_stage2.paired`'s `arm` pairs also differ in the effective gain (`gain_on ""` means world gained, person not), so the comparison is "arm plus its default gain", not one factor as NOTES states.

## Checked and found sound
- **Value printing across every hop:** bools, floats (`0.0`, `0.05`, `0.1`, `0.4`), `None` → `""`, and ints all reach the reader as identical strings, through CSV directly and through JSON then `_as_csv`. Verified on a real Stage 3 cell and on a reused Stage 2 cell (`000_s3-p-5.csv`, `134_oat-p-5.csv`), and on `gain_on` for cells 000, 003 and 158.
- **The settings refusal works:** the mutated plan entry was refused with `{'units': ('physical', 'normalized')}`, rc=1.
- **The `_outside` trigger** reads each layer at that layer's own extended pair, and threshold keys match across files (same printed text). No NaN medians exist, so NaN never caused a trigger.
- **Bounds:** the `bottom` flag on ideal-layer pairs is correct. The extended selection runs over EXTENDED (0.70–0.999) even though the ideal grid goes down to 0.5.
- **Concurrent writes:** shards write the same `stage3_cells.json`, and each cell file is written atomically, so a `.tmp` file is never globbed.

**Commit claims:**
- d745e86, "7 reused, 224 cells" at 140 cells: consistent with 7 levels × 32. I can't re-derive it at 140 cells.
- 3e239ce, counterparts are cells 12 and 100: holds (cell 12 in my run; 100 by index arithmetic, and reading.csv shows cell 100 is the world centre's cross copy).
- 3e239ce, the refusal paths: the settings refusal holds; the others I didn't rerun.
- d4b83a0, "as-shipped cells read row 3 at E = 6 and 20": holds. E = 0 reads row 6.
- e10215b, the file is read_stage2's 12 levels less world `P = 500`, with person `P = 500` last: holds.
- §10, "median miss of 0.717 against 0.703": holds (0.7165 against 0.7025).
- §10, 235 and 94 h: hold as loaded-machine estimates (SHOULD-FIX 3).

**Author's measurement on SHOULD-FIX 3 (not the reviewer's text):** on the mini, the first 68 Stage 3 cells (four shards, load average about 9–11) took 10,092 s of process time against an estimate of 21,173 s, a ratio of 0.48. A mini cell (`032_s3-p-5.csv`) is byte-identical to the same cell run on the main Mac.
