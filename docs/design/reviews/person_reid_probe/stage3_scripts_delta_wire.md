# Wire integrity delta review: the fold of the re-ID probe's reader review

**Scope:** `git diff --cached` on `phase1/slice2-design` (base e10215b): `spikes/person_reid_probe/{cellfile.py, stage2.py, stage3.py, read_stage2.py, read_stage3.py}`, protocol §10's new rulings, `stage3/triggers.json` and `stage2/stage2_cells.json`. While I worked, the author changed `read_stage2.py`, `read_stage3.py` and `protocol.md` again, unstaged (new NOTES, `world_row3_unattributed`, `read_stage3` reading Stage 2 with `partial=False`). My runs used the working tree.

**What I ran** (outputs under `<scratchpad>/delta_wire/`):
- **Cell 160.** I copied Stage 2 and ran its missing cell 160 (`oat:place=shared`) with the new `stage2.py`: 342 s, rc 0. Rewriting `stage2_cells.json` over the committed listing raised no "plans other cells" refusal, so the committed listing equals `stage2.cells()`.
- **read_stage2 on all 161 cells.** 13 triggered levels, `partial: false`, equal to the hand-made file's `triggered ∪ not_run`, so the row 3 fine-selection ruling changed no trigger.
- **read_stage2 on the committed 160 cells.** Without `--partial` it refuses and names `[160]`. With `--partial` it writes `partial: true, missing: [160]`, and `stage3.load_triggers` refuses that output.
- **stage3.py on the remote copy, old listing in place.** With `--indices ""` it refuses: "not a version 1 plan listing". `read_stage3 --partial` refuses the same way.
- **After moving the listing aside to `stage3_cells.v0.json`.** New code writes the v1 listing (352 cells); every entry's kind and settings equal the v0 entry at the same index. `read_stage3 --partial` reads all 68 old cells, rc 0, 284 missing, each labelled `unrecorded (see provenance.txt)`. Without `--partial` it refuses.
- **Old code against new code.** Old cell 53 (`s3:p=5`) rerun with the new code into a fresh directory: `cmp` **byte-identical** to the remote machine's old-code file.
- **Refusals in `stage3.plan`.** An unknown arm (`Person`), a crossed factor (`ranges`), the centre's own value (`n=6`), `stress=true`, and a duplicate level: all refused.
- **Duplicate timing line.** I appended the new-code timing line for cell 53 to a copy of the old output and read it back (SHOULD-FIX 2).
- **Empty bar values.** Scanned every cell file: they occur only in selections a layer doesn't have (ideal `at_0.85`, shipped `fine`).

## Status of earlier findings (Wire lens)

| # | Finding | Status | Read from the tree |
|---|---|---|---|
| SF1 | Stage 3 records no code provenance | **open (partly fixed)** | Each timing line carries `code`; `read_stage3` reports `code_versions` per level. Missing: the Maxim commit; a comparison with `stage2/provenance.txt` (the reader reports a mixture, doesn't refuse it); and the hash is taken when the cell finishes, not when the code loads (SHOULD-FIX 1). |
| SF2 | The triggers hop accepts any shape; a partial Stage 2 reads silently | **fixed, except the version** | `_level` refuses each bad shape; `read_stage2` refuses missing cells unless `--partial` and records it; `load_triggers` refuses a partial or pre-flag read and requires `run ∪ not_run` to equal the reader's set. No format version (NIT 6). |
| SF3 | §10 drops "at Stage 2's load" | **fixed** | §10 says it, with 0.48 and about 45 h; the plan estimates 145.2 h, reproduced. |
| N4 | `SETTINGS` restated | **fixed** | `cellfile.SETTINGS` is the one owner; `stage2` checks `Cell` against it on import; `_check_header` refuses other columns. |
| N5 | A bar that isn't `"True"` reads False | **fixed, narrowly** | Values outside `True`/`False`/`""` are refused; `""` is accepted for every bar (NIT 5). |
| N6 | `reading.csv` carries Stage 2's index and kind | **fixed** | No cell is reused. |
| N7 | Unpaired cells don't refuse | **fixed** | `counterpart_of` raises. |
| N8 | Stress levels are row 1 by construction | **fixed** | Stated in NOTES. |
| N9 | Smaller edges | **fixed** | Resume checks settings and kind; stage3 checks Stage 2's controls; `index_of` splits on `_`; no `arm` pair. |

## Hop table (new and changed formats)

| Contract | Producer | Consumer | What the consumer gets |
|---|---|---|---|
| Plan listing v1 (`stage2_cells.json`) | `stage2.write_listing` → `cellfile.write_listing` (version, stage, cells with text settings; atomic; refuses another plan) | `read_stage2.load_cells` → `read_listing`, `planned_files`, `load_cell` | Version and 0..n-1 order checked; names must be `file_name(index, kind)`; stray or duplicate files refused; kind and settings must equal the entry. Sound; the committed listing matches the code. |
| Plan listing v1 (`stage3_cells.json`), header `stage`/`triggered`/`not_run`, `factor`/`value` per entry | `stage3.main` via `_listing` | `read_stage3.load_planned`, `read` | Levels must equal the cells' (arm, factor, value) set. `value` isn't checked against `settings[factor]` (NIT 7). The header records the last writer's `not_run`; `load_triggers` revalidates it at every start. |
| Cell file | `cellfile.write_cell` (old code: `stage2._write_cell`, same columns and `.tmp` rule) | `cellfile.read_cell`, `settings_of`, `check_finished` | Settings columns exactly `SETTINGS`; each layer present, on one grid, thresholds equal to the grid in order; bar values held to bool text; rows agree on kind and settings. The 68 old-code files pass; one is byte-identical to new code's. |
| `timing.jsonl` `code` | `stage2.run_cell` (`code_version()` at the cell's end) | `read_stage3._versions`, `_levels` | Lines without `code` read as `unrecorded`. Last line per index wins (SHOULD-FIX 2). Stage 2's reader shows no code versions, though cell 160 is new code (NIT 4). |
| `read_stage2` → `triggers.json` | `read_stage2._triggers` | `stage3.load_triggers` | Reads `partial` (absent counts as partial) and `triggered`. Nothing ties it to the `stage2_out` stage3 is given (NIT 6). |
| Hand-made `stage3/triggers.json` | the author | `load_triggers`, `plan` | 11 run and 2 not run, together the reader's 13 (verified). Its run list is the list the old shards planned from (same 352 cells, same order, verified via v0). |
| Old listing → `stage3_cells.v0.json` | old `stage3.main` | none | Refused loudly by new readers and writers; an old shard restarting rewrites the old format and is then refused. Sound. |

## New findings

### SHOULD-FIX 1: `code_version()` hashes the files on disk when a cell finishes, not the code that computed it

`stage2.py::run_cell`, `stage2.py::code_version`. If the next fold is deployed into the remote probe directory while new-code shards run, every cell finished afterwards records the new files' hashes while computing with the old code, and `levels.json` states that wrongly and silently. P = 500 cells run for hours, so the window holds within one cell. The Maxim commit isn't recorded. **Fix (unverified):** compute the digest at import; add the Maxim version; have `read_stage3` refuse mixed shared modules without a recorded ruling.

### SHOULD-FIX 2: during the transition, new-code shards race old shards on the same cells, and `_versions` mislabels the result silently

Old shards partition the 341 non-reused cells; new `--shard k/n` runs partition all 352. Both check `path.exists()` only before a cell starts, so they can compute the same cells. `_versions` keeps the last line per index: with a new-code line appended for cell 53, `levels.json` reports cell 53 as new code, with no warning. The two writers also share `NNN_….tmp`; a resulting truncated file would be caught by `read_cell`. **Fix (unverified):** until the old shards finish, run new code only with `--indices` on the 11 formerly reused cells; `_versions` refuses or lists an index with two differing `code`s; per-process `.tmp` names.

### NIT 3: the pointer "see provenance.txt" outlives its file

Old cells point to `provenance.txt`; if a new launcher overwrites it, they point to the new one. Keep it as `provenance.v0.txt` and name that in the label.

### NIT 4: `read_stage2` surfaces no code versions

Cell 160 is new code and 0..159 old; the `world:place=shared` trigger compares the two, and the outputs don't say so.

### NIT 5: an empty bar is accepted wherever it appears

`cellfile.py::_check_layer` allows `""` for every bar; allow it only when `sel_<name>` is empty.

### NIT 6: the triggers hop has no version and no link to its Stage 2

Record the listing's sha256 in `triggers.json` and compare it in `load_triggers`.

### NIT 7: smaller edges

- `read_stage3.py::load_planned` doesn't check `entry["value"] == settings[entry["factor"]]`.
- `stage3.py::_todo` turns a malformed `--indices` into a raw `ValueError` (loud).
- Working tree only: `read_stage3.read` now reads Stage 2 strictly, so `partial` describes Stage 3 alone; correct now.

## Found sound

- **Old listing to new is loud in both directions.**
- **The new plan is the old plan, index for index** (352 cells, verified against v0).
- **Old-code cell files pass `read_cell`** and are read as the same cells (68 read; one checked byte for byte).
- **Old timing lines without `code`** read as `unrecorded`, not as an error.
- **The `--partial` chain cannot pass silently:** read_stage2 marks `partial` → stage3 refuses → read_stage3 without `--partial` refuses.
- **Value text round-trips** through `as_text`, the CSV and the JSON listing.

**Author's notes (not the reviewer's text):**
- Folded now (readers only, whose hashes no running cell records): SHOULD-FIX 2's labelling (`read_stage2.code_versions`, shared by both readers, lists every distinct version per cell and marks `MIXED`; tested by appending a second line for cell 53); NIT 4 (a `code` column in Stage 2's `reading.csv`: 160 unrecorded, 1 new-code); NIT 6's first half (`triggers.json` carries `version` and the listing's sha256); NIT 7's value check.
- SHOULD-FIX 2's race: the reruns use exactly `--indices 1,33,65,97,129,164,196,228,260,292` and `--indices 321` (`stage2/chain_v1.sh`); no new-code `--shard` run is started while the old shards run.
- NIT 3: `out3/provenance.txt` is appended to, never overwritten (`chain_v1.sh`), so the old cells' pointer stays valid.
- Deferred to the post-run fold (they edit `cellfile.py`, `stage2.py` or `stage3.py`, whose hashes running cells record): SHOULD-FIX 1 (hash at import, the Maxim version), per-process `.tmp` names, NIT 5, and NIT 6's check in `load_triggers`.
