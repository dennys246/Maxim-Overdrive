# Delta review: Architecture lens, fold of the re-ID probe readers review (spike scripts)

**Reviewed:** `git diff --cached -- spikes/person_reid_probe/` on `phase1/slice2-design`. The fold is staged and not committed; HEAD is e10215b. The diff touches `cellfile.py` (new), `stage2.py`, `stage3.py`, `read_stage2.py` and `read_stage3.py`. For context I also read the staged `stage3/triggers.json`, `stage2/stage2_cells.json` and protocol §10. I changed nothing in the repository.

**What I ran** (outputs under `<scratchpad>/delta_arch/`):
1. `read_stage2.py` on the committed `stage2/` without `--partial`. It exits 1 with `listed cells without a file: [160]`.
2. The same with `--partial`. It exits 0. It triggers the same 12 levels as before, and `triggers.json` records `partial: true`.
3. A scratch copy of `stage2/` with a stand-in cell 160: `154_oat-place-fixed.csv` relabelled `oat:place=shared` (made-up data, used only to exercise the structure). The reader exits 0 without `--partial` and triggers 13 levels, `world place=shared` among them.
4. `stage3.py … --estimate` on Maxim's venv against (3). It reports 352 cells, 145.2 h, and no cell without an estimate. Against (2) it refuses: "from a partial read of Stage 2".
5. The plan order: I compared HEAD's `CROSS` and triggered order with the fold's `ORDER` and staged triggered list. They are identical, so indices and file names are unchanged, as the in-progress run requires.
6. A resume of an old-format directory: `cellfile.write_listing` over a HEAD-style `stage3_cells.json` (a bare JSON list). It refuses: "is not a version 1 plan listing".

## Status of earlier findings (read from the staged tree)

| # | Finding (earlier severity) | Status | Evidence |
|---|---|---|---|
| 1 | `read_stage2::one_at_a_time` dropped an arm when its centre was missing; Stage 2's completeness was never checked (SHOULD-FIX) | **fixed** | `stage2.write_listing` writes `stage2_cells.json` (161 entries). `cellfile.planned_files` refuses stray and duplicate files and returns the missing ones. `load_cells` refuses missing cells unless `--partial`. `centres_of` refuses unless an arm has exactly one centre, and the `continue` is gone. `stage3.load_triggers` refuses a partial read. Runs 1, 2 and 4. |
| 2 | No single owner of the cell-file format (SHOULD-FIX) | **fixed for the named scenario; residue is new NIT 1** | `cellfile` owns `SETTINGS`, `CENTRE_KINDS`, the file-name and index rules, the writer, the header check and the listing. `stage2` asserts at import that `Cell`'s fields equal `("kind", *SETTINGS)` and that the centre kinds match. `read_cell` refuses a header whose settings columns differ, so a new `Cell` field now fails loudly at both ends. |
| 3 | `stage3.main` copied Stage 2's runner through three private names (SHOULD-FIX) | **fixed** | One public `stage2.run_cell(out, index, cell, *, grid, seeds, ref)`, called by both mains. No `SLF001` and no `stage2._*` left in `stage3.py`, `read_stage3.py` or `read_stage2.py` (grep). Timing lines are uniform and now carry `code`. |
| 4 | Resume identity was (index, kind) only (SHOULD-FIX) | **fixed** | `cellfile.check_finished` compares kind, every setting and the shipped grid with the cell being resumed, before it skips. `write_listing` refuses to overwrite a listing that plans other cells. |
| 5 | The owner's ruling lived only in a hand-edited file (SHOULD-FIX) | **fixed for the set; order deferred** | `load_triggers` refuses unless `triggered ∪ not_run` is exactly the reader's set, with no overlap. The order still lives in the hand-edited list. Changing that is excluded while the run is in progress (the constraint). Trigger to revisit: the Stage 3 run completes. |
| 6 | `CROSS` restated Stage 2's levels (NIT) | **fixed** | Both stages use `stage2.MECHANISMS`. `ORDER` picks Stage 3's order explicitly, and its comment warns that changing it moves every index. |
| 7 | Kind strings carry identity and are parsed in three places; an arm typo planned world cells (NIT) | **partly fixed, open** | Fixed: the arm typo (`_level` refuses an unknown arm, an unknown factor and the centre's value), and `read_stage3`, which now takes factor and value from the listing entry. Still open: `stage3._listing` builds the listing's `factor`/`value` by parsing `c.kind[3:]`, `_report_estimate` parses it again, and `read_stage2.one_at_a_time` parses `kind[4:]`. |
| 8 | `read_stage2::main` kept parallel kind-keyed dicts (NIT) | **fixed** | Cells are keyed by index (`by_index`), and centres come from `centres_of`. The special case is gone. |
| 9 | `read_stage3` mixed two index spaces (NIT) | **fixed by removal** | No Stage 2 cell is reused (§10 ruling), so every row's `index` is a Stage 3 index. |
| 10 | Reused cells' grid was not checked (NIT) | **fixed by removal** | Reuse is gone. `load_cells` also refuses cells run on different shipped grids. |

## New findings

### SHOULD-FIX 1: the fold cannot resume or read the Stage 3 run in progress, and nothing says how that output migrates

`stage3.py::main → cellfile.write_listing → read_listing`, and `read_stage3.py::load_planned → cellfile.read_listing`.

The run in progress was started by HEAD's `stage3.py`, which wrote `stage3_cells.json` as a bare list of `asdict` rows with `reused_stage2_index` and skipped the 11 reused cells. The fold's `read_listing` accepts only a `{"version": 1, …}` dict (run 6). So:
- rerunning the fold's `stage3.py` on that directory refuses at `write_listing`, before it runs any cell;
- `read_stage3.py` refuses that directory outright, with `--partial` too;
- deleting the old listing by hand would let the run resume (`check_finished` accepts the old cell files; their timing lines lack `code`, which `_versions` reports as "unrecorded"), but that procedure exists only by inference: it is not in the docstring, `provenance`, or §10.

The refusal is the right behaviour, and it is loud. What is missing is a stated migration. **Failure scenario:** the run finishes, the reader stops, and the next step is a hand improvisation on the run's only copy with no recorded procedure. **Fix (unverified):** a recorded `--list-only` regeneration, or a `write_listing` that replaces a pre-version listing only after checking its cells match the new plan.

### SHOULD-FIX 2: the committed Stage 2 output lacks cell 160, so neither the committed `triggers.json` nor Stage 3 can be reproduced from the tree

`stage2_cells.json` lists 161 cells, but `stage2/cells/` holds 160 files, with no 160th timing line and no provenance line. The staged `triggers.json` says "all 161 Stage 2 cells read (the vendor cell, oat:place=shared, included)". Run 1 shows the tree's data refuses a complete read; run 4 shows `stage3.load_triggers` refuses the partial one. **Fix (unverified):** commit cell 160's file, timing line and provenance line with this record, or reword `from`.

### SHOULD-FIX 3: `read_stage3.py::read` reuses Stage 3's `--partial` for Stage 2 and throws away Stage 2's missing list

`stage2_cells, _ = r2.load_cells(stage2_out, partial=partial)` makes one flag mean "Stage 3 in progress" and "Stage 2 incomplete". With `--partial`, Stage 2's missing cells are discarded, so `levels.json` can say `"partial": false` while Stage 2 was read partially. A missing counterpart or centre still fails loudly; a missing oat cell leaves no trace. **Fix (unverified):** read Stage 2 with the completeness Stage 3 needs, independent of Stage 3's flag.

### NIT 1: `cellfile.py`'s docstring claims sole ownership, but row content is split between `stage2.summarize` and `read_stage2._layer`

`sel_<name>`, `<bar>_<selection>` and the rate suffixes are written in `stage2.summarize` and restated in `read_stage2` (`BARS`, `SELECTIONS`, the suffix tuple). `read_stage2._gained` copies `Cell.gain`; change its default rule and the `gained_pair_*` flags flip silently. `stage2._centre_pairs` reads the centre file with a raw `csv.DictReader`, skipping the completeness checks. Can wait for the run.

### NIT 2: `stage3.plan` discards factor and value and re-derives them from the kind

`_listing` and `_report_estimate` parse `c.kind[3:].split("=", 1)`. Safe for today's values.

### NIT 3: `stage2.run_cell` prints a line, and both callers print a second line for the same cell

## Found sound

- **One runner, one resume rule.** `run_cell` takes `grid`, `seeds`, `ref` keyword-only, resumes only after checking the file holds this exact cell, and writes timing, file and controls in one place. `_controls` keys on `control:` and `finding:` kinds, so `s3:` cells never touch control files.
- **Import-time agreement between `Cell` and `cellfile`.** Format drift becomes a refusal before anything runs. The readers stay stdlib-only, and the narrow `sys.path` insert keeps `-I` meaningful.
- **Listing as the trust anchor.** A cell file is trusted only where it matches its listing entry. `read_listing` requires indices `0..N-1` and a version. `write_listing` refuses another run's directory.
- **Trigger provenance.** `load_triggers` holds the hand-split file to the reader's set exactly, and refuses a partial read or a pre-flag one (`get("partial", True)`).
- **Plan refusals are structural, not band-aids.** For the current triggers none fires (352 = 11 × 32), and the order matches HEAD (run 5).
- **Code versioning.** Each timing line carries every probe module's hash; `read_stage3` reports versions per level.
- **The vendor cell does not perturb the 160 existing cells.** `_environment` draws in the same order for `drawn` and `fixed`, and the vendor cell is appended at index 160.

**Author's notes (not the reviewer's text):**
- SHOULD-FIX 1: the migration was done on the mini by a recorded script, `chain_v1.sh` (it moves the old listing to `stage3_cells.v0.json` and logs the step and the new code's hashes in `out3/provenance.txt`); the script is committed with the Stage 3 output.
- SHOULD-FIX 2: cell 160 runs on the mini now; its file, timing and provenance lines are committed with the fold, so the record is complete when committed.
- SHOULD-FIX 3: fixed in the fold (`read_stage3` reads Stage 2 strictly).
- NIT 3: deferred until the Stage 3 run finishes, since removing the line changes `stage2.py`'s hash and the cells running on the mini record the current one.
