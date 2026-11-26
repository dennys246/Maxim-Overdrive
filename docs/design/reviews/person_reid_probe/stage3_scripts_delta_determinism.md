# Delta review: the fold of the re-ID probe's readers and Stage 3 scripts. Determinism and replay lens, with concurrency

**Reviewed:** `git diff --cached -- spikes/person_reid_probe/` on `phase1/slice2-design` (HEAD e10215b, fold staged and not committed): `cellfile.py` (new), `stage2.py`, `stage3.py`, `read_stage2.py`, `read_stage3.py`, plus the staged `stage3/triggers.json`. Earlier report: `stage3_scripts_determinism.md`.

**Tree note.** While I worked, the working tree had unstaged edits to `read_stage2.py` (NOTES, a new `world_row3_unattributed` flag) and `read_stage3.py` (NOTES, `partial=False` on Stage 2). The compute files (`cellfile.py`, `stage2.py`, `stage3.py`) had none; their sha256 values match the `code` hashes I recorded. The unstaged reader edits are not covered by this round.

**What I ran** (outputs under `<scratchpad>/delta_det/`, one Maxim process at a time):
- `cmp.py`: old (HEAD) against new `stage2.cells()`, `stage3.plan()`, `repr` and `seed_for(0)` for every cell, and the old `reused` map.
- `env.py`: old against new `_environment` over place ∈ {drawn, fixed}, e ∈ {0, 6, 20}, p ∈ {5, 20, 100}, comparing outputs and the generator state afterwards.
- Stage 2 cell 134 and Stage 3 cell 53 rerun on the new code.
- `resume.py`: the new `check_finished`, `write_listing` and `planned_files` against a copy of the 68 old-code remote cells.
- `race.py`: two processes calling `write_listing` concurrently.
- Truncation and duplicate-file probes, and reader reruns.

## Status of earlier findings

| # | Finding | Status | Evidence from the tree |
|---|---|---|---|
| SF1 | Truncated cell file accepted by resume and reader | **open (partly fixed)** | Lost or reordered whole rows are refused (`_check_layer` compares `threshold` with `grid`). A last row cut mid-field is still accepted: SF-A. |
| SF2 | Reused cell is the triggering draw; note false | **fixed** | `reused()` is gone; every plan cell runs on `s3:` seeds; NOTES states the ruling. |
| SF3 | Stray or duplicate cell file silently changes the reading | **fixed** | `planned_files` refuses duplicate indices and unlisted names. |
| NIT4 | Dedup keeps the first trigger's kind | **fixed** | `plan` refuses a collision; `_level` admits only one-at-a-time factors at non-centre values. |
| NIT5 | Start-up writes not atomic; a relaunch can replace the plan | **mostly fixed** | `write_listing` refuses another plan and writes via tmp plus rename. Residue: the tmp name is shared across processes (NIT-C); `implementation_notes.json` still uses plain `write_text`. |
| NIT6 | `counterpart_to_level` key order follows the plan | **fixed** | `dict(sorted(moves.items()))`; a `read_stage2` rerun was byte-identical. |

## The fold's claims

**(1) No Stage 2 or Stage 3 cell's index or seeds moved: verified.** New `stage2.cells()[:160]` equals the old list in `repr` and `seed_for(0)`; index 160 `oat:place=shared` is appended. New `stage3.plan()` equals the old: 352 cells, identical `repr` and seeds. `_environment` is byte-identical for `drawn` and `fixed` over all 18 settings, with an identical generator state afterwards.

**(2) `run_cell` reproduces the old loop: verified.** Stage 2 cell 134 on the new code is `cmp` IDENTICAL to the committed file, and the `stage2_cells.json` it wrote is identical to the staged one. Stage 3 cell 53, new code on this Mac, is IDENTICAL to the old-code file the remote machine wrote (`053_s3-p-5.csv`), so the check is also cross-machine. `run_cell` calls `_controls` for Stage 3 cells too, a no-op for `s3:` kinds.

**(3) Concurrency of the transition: safe as planned, with two caveats.**
- Old shards and new processes write disjoint cells: the old shards' todo excluded exactly {1, 33, 65, 97, 129, 164, 196, 228, 260, 292, 321}, and the copied remote output confirms 1, 33 and 65 are absent. This holds only if `--indices` names exactly those 11; I could not see the command. An index an old shard hasn't reached yet would be computed twice, since no file exists while a cell is in flight.
- Resume accepts the old shards' files: all 68 pass `check_finished` against the new plan.
- Two new processes starting together can race: NIT-C.
- An old shard relaunched mid-transition would rewrite the old-format listing; every new-code start and reader then refuses it. Loud, not corrupting.
- Concurrent appends to `timing.jsonl` are single short `O_APPEND` writes and don't interleave on a local file system.

**(4) `code_version` can record code that didn't run: yes** (SF-B).

## New findings

### SF-A (SHOULD-FIX): a last row cut mid-field still passes both resume and the reader

`cellfile.py::_check_layer` / `read_cell`. `csv.DictReader` fills missing trailing fields with `None`, and the grid check reads only `threshold`, which precedes every rate column. I cut the last line of `053_s3-p-5.csv` after `merge_p10`: `check_finished` accepted it (resume would skip the cell for good), and `read_stage3.py --partial` exited 0 with output identical to the intact cell's, because 0.999 isn't on the read pair. **Fix (unverified):** refuse any row holding a `None` value (short row) or a `None` key (long row).

### SF-B (SHOULD-FIX, provenance): `code_version` hashes the files on disk when a cell finishes, not the code that ran

`stage2.py::code_version` is read at each cell's end, hours after import. If the code directory is re-synced mid-run, later cells record the new files' hashes while executing the old code, and `read_stage3._versions` reports a version the cell wasn't computed by. The hashes also don't cover the Maxim commit or the numpy build, which live in `provenance.txt`. **Fix (unverified):** compute the hashes once at import.

### SF-C (SHOULD-FIX, replay): the vendor cell's output, which a committed ruling cites, is not in the tree

The staged listing names 161 cells; `stage2/cells/` holds 160; `read_stage2.py` on the tree refuses "listed cells without a file: [160]". `stage3/triggers.json` and §10 cite a result that can't be reproduced from the tree, and `stage3.py` can't be launched from it. **Fix:** commit cell 160's file and its timing line with this fold.

### NIT-C: concurrent `write_listing` calls share one tmp name and can crash a starting process

`path.with_suffix(".tmp")` is the same for every process (and `write_cell`'s per-cell tmp for duplicate runners). Two processes calling `write_listing` 300 times each: 20 and 60 calls raised `FileNotFoundError`; the final file was valid. At a real start, the worst case is one new process dying before it runs a cell; loud, fixed by a restart. **Fix (unverified):** a per-process tmp name, or start the second process after the first prints its first cell line.

### NIT-D: the new notes overwrite the old shards' notes and overstate the old cells' provenance

`stage3.py::main` rewrites `implementation_notes.json` on every start; its line "Each cell's timing line records the sha256…" is false for the old-code cells (0 of 68 copied lines have `code`). `read_stage3` labels them "unrecorded (see provenance.txt)", so the reading is honest; the notes file is not. The byte-identity results (cells 53 and 134) are the evidence that old and new code compute the same cell.

## Found sound

- **Seeds and indices.** A cell depends only on its `repr`; appending cell 160 and the `shared` branch moved nothing.
- **Byte-identity.** The new `run_cell` is byte-identical to the old loop in both stages, and across machines for cell 53.
- **Old-format listing.** Refused loudly, so moving it aside first is required and sufficient.
- **Readers.** `planned_files` and the duplicate check make the input set exact; reruns are deterministic.
- **`_versions`.** The last timing line per index wins, which is correct under this code.

**Author's notes (not the reviewer's text):**
- Deferred to one post-run fold, trigger "the Stage 3 run on the mini finishes, before the final Stage 3 read", because each edits `cellfile.py` or `stage2.py`, whose hashes the running cells record: SF-A (refuse short and long rows), SF-B (hash at import), NIT-C (per-process tmp names), NIT-D (notes say which cells are old-code). The mini's code copy (`probe_v1/`) is not touched until then, so SF-B's window does not open in this run.
- SF-C: cell 160 is committed with the fold.
- (3): the reruns use `--indices 1,33,65,97,129,164,196,228,260,292` and `--indices 321`, exactly the old reused set (`chain_v1.sh`, committed with the Stage 3 output).
