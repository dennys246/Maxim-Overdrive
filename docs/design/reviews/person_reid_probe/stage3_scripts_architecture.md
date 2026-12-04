# Pre-push review: Architecture lens, person re-ID probe Stage 2 reader and Stage 3 (spike scripts)

**Reviewed:** `git diff 9f8f381..HEAD -- spikes/person_reid_probe/` on `phase1/slice2-design` (HEAD e10215b). Three new files: `read_stage2.py`, `stage3.py`, `read_stage3.py`. Context I read but did not review: `stage2.py` (`Cell`, `cells()`, `summarize`, `_cell_file`, `_write_cell`, `_check_resumed`, `main`), protocol §5 and §10, `stage2/provenance.txt`, and the committed `stage3/triggers.json`.

**What I ran** (all outputs are under `<scratchpad>/review_s3_arch/`; I changed nothing in the repository):
1. `python3 -I read_stage2.py stage2 stage1_selected.csv r2`. It exits 0 and reads 160 cells. Its `triggers.json` names the same 12 levels as the committed `stage3/triggers.json` (11 triggered plus 1 not_run). The committed file is a hand edit of this output: person P = 500 moved to the end, `from`, `ruling` and `not_run` added, `cells_read` dropped.
2. `stage3.py … --estimate` on Maxim's venv. Output: 352 cells, 11 reused from Stage 2, 341 to run, 141.2 h, no cell without an estimate.
3. I wrote `stage3_cells.json` from `stage3.plan` and `stage3.reused`, without running any cell, then ran `read_stage3.py … --partial`. It read the 11 reused cells and paired each with a counterpart. The reused map is `[(1,132),(33,134),(65,136),(97,139),(129,140),(164,143),(196,146),(228,152),(260,153),(292,154),(321,135)]`. World E = 0 maps to oat index 152 and not to the as-shipped cell 155, as the docstring says.
4. I deleted `003_centre-world.csv` from a copy of the Stage 2 output and ran `read_stage2.py` again (finding 1).
5. `shasum stage2.py` matches the hash in `provenance.txt` (398dfa65…), so the Stage 2 data was produced by the `stage2.py` in this tree.

---

## Findings

### SHOULD-FIX (high priority; arguably BLOCKER as a silent swallow): `read_stage2.py::one_at_a_time` drops a whole arm when its centre is missing, and nothing checks that Stage 2 is complete

`one_at_a_time` does `if centre not in cells: continue`, and `main` reads whatever `*.csv` files are in `cells/`. Nothing checks that the 160 planned cells are all there. `check_controls` only needs the two control JSONs, and those depend on the person centre, not on A-world's centre. A Stage 2 output that is missing `003_centre-world.csv` (a shard not finished, a partial copy, a cell file lost) therefore passes every check. In that case:
- every A-world level is silently left out of `comparisons.json` and `triggers.json`;
- `paired` quietly counts fewer pairs;
- `triggers.json` still looks valid, and `stage3.py` plans Stage 3 without the world arm.

**Evidence (run 4):** with 159 cells the reader exits 0 and its triggered list is `[('person','n','4'), ('person','p','5'), ('person','p','500'), ('person','stress','True'), ('person','names','c'), ('person','names','d')]`. All six world levels are gone, and no warning is printed. `cells_read: 159` is recorded, but nothing compares it to anything.

The committed result is not affected, because the real directory has all 160 cells and run 1 reproduces the trigger set. The reader still decides what Stage 3 runs, and today only luck protects that output.

**Fix (unverified):** refuse on a missing centre instead of `continue`. Also refuse unless the cell indices are exactly `0..N-1` with one file each, where N is the length of the Stage 2 plan. Stage 2 would need to write N (for example a `stage2_cells.json` listing like Stage 3's), because the stdlib reader cannot import `stage2.cells()`.

### SHOULD-FIX: the Stage 2 cell-file format has no single owner, and the readers restate it

Different scripts own different parts of the format:
- `stage2.py` writes the format: `asdict(cell)` columns, then `layer`, `grid`, `sel_*` and `{bar}_{selection}`, rate columns `*_med/_p10/_p90`, the file name `{index:03d}_{kind with : and = replaced}.csv`, the centre kinds `CENTRE.kind`/`WORLD_CENTRE.kind`, and `Cell.gain`.
- `read_stage2.py` restates it: `SETTINGS` (Cell's fields minus `kind`, typed by hand), `CENTRES` (the two centre kind strings), `BARS`, `SELECTIONS`, `index=int(path.name[:3])` (the naming rule) and `_gained` (a copy of `Cell.gain`).
- `read_stage3.py` restates it again: `_file` globs `f"{index:03d}_*.csv"`, and `_as_csv` assumes the writer's text form ("Python's str, None as empty").
- `stage3.py::estimate` restates the centre kinds as literals, `"centre" if … else "centre:world"`, even though it imports `CENTRE` and `WORLD_CENTRE`.

**Failure scenario:** add a field to `Cell`, say a new mechanism `merge`. `stage2.py` writes it, but `read_stage2.load_cell` silently drops it from `settings`. Then:
- `paired` groups cells that differ only in `merge` as if they were one condition, and the `len(g) == 2` filter quietly drops or mispairs them;
- `read_stage3.load_planned`'s settings check no longer sees a plan/file mismatch in `merge`;
- `counterparts` keys two different cells to one settings tuple, so the last one wins.

None of these fails loudly. Renaming a centre kind gives the same class of silent failure in `estimate` (it returns `None` and the cells show up as "no estimate").

**Root cause:** the stdlib constraint on the readers (they cannot import numpy-bound `stage2`) forced the format to be copied rather than shared. A stdlib-only module (call it `cellfile.py`) could hold the column layout, the naming rule, the centre kinds, the gain rule and the CSV writer. `stage2`, `stage3`, `read_stage2` and `read_stage3` would all import it. There is a cheaper partial fix for `SETTINGS`: derive it from each file's header (the columns before `layer`, minus `kind`). I checked against `155_shipped.csv` that these are exactly `SETTINGS`. Both fixes are unverified beyond that header check.

### SHOULD-FIX: `stage3.py::main` re-implements `stage2.main`'s per-cell runner through three private names

The docstring says Stage 3 is "reusing stage2.py's runner". It actually copies the loop body: the resume check, `run_seed` over the seeds, the timing line, and the write-if-50-seeds. It reaches the pieces through `stage2._cell_file`, `stage2._check_resumed` and `stage2._write_cell`, each with `noqa: SLF001`, plus `read_stage3` uses `r2._write_csv`. The copy has already drifted. Stage 3's timing lines leave out `shipped_thresholds`, `ideal_s` and `shipped_s`, which Stage 2 records. An estimate or layer-cost analysis that reads Stage 3's `timing.jsonl` the way it reads Stage 2's will get a `KeyError`, or will silently mix records with different fields.

This is the "fix repeated per call site" pattern. Any change to the run-and-write step (for example a provenance stamp, or a settings check on resume) has to be made twice, and the copy that misses it goes stale.

**Fix (unverified):** expose one public `stage2.run_cell(out_dir, index, cell, grid, seeds, ref) -> timing` that does resume, run, timing and write. `stage2.main` calls it and then `_controls`; `stage3.main` calls it alone. That removes all three `noqa: SLF001` uses in `stage3.py`.

### SHOULD-FIX: resume identity is (index, kind), and a Stage 3 kind names 32 cells

`stage2._check_resumed` checks only the shipped grid of an existing file. In Stage 2 this is only fragile, because `cells()` fixes the order in code. In Stage 3 the index depends on two things:
- the order of the hand-edited `triggers.json`;
- the order of `CROSS` and the `seen` dedup.

All 32 cells of a level share the kind `s3:<factor>=<value>`, so a file named `i_s3-n-4.csv` can hold any of that level's 32 settings.

**Failure scenario:** someone reorders `CROSS["sigma_w"]` to `(0.4, 0.1)` mid-run, or reorders the tuple's keys. The runner reports every finished cell as "done already" and skips it, although the file holds different settings. The run looks complete. `read_stage3.load_planned`'s settings comparison then refuses the files, so the error does surface, but only at read time and after the compute hours are spent. Today `read_stage3` is the only thing that checks identity by settings.

**Fix (unverified):** `_check_resumed` should compare the file's settings columns with `asdict(cell)`. That fixes the root in `stage2` for both stages and makes the read-side check a second line of defence instead of the only one.

### SHOULD-FIX: the owner's ruling lives in a hand edit of a generated file, and no check holds it to the reader's output

`stage3.py` plans from `triggered` alone and never looks at `not_run` or at what `read_stage2` produced. The 10 + 1 ordering that the ruling requires ("then person P = 500") is encoded only by where an entry sits in the hand-edited list. Two things follow:
- Nothing would catch an edit that drops a level without listing it in `not_run`, or adds one that never triggered.
- Regenerating the file from `read_stage2` would put person P = 500 back in third place and shift 256 indices (see the previous finding).

I checked the set by hand in run 1, and it matches today.

**Fix (unverified):** `stage3.py` reads `read_stage2`'s generated `triggers.json` and a separate ruling file (`run_last` and `not_run`, each citing §10). It refuses unless `triggered ∪ not_run` equals the reader's set, and it derives the order from the ruling.

### NIT: `stage3.py::plan` and `CROSS` restate Stage 2's cross levels

`CROSS` copies the literal levels of `stage2.cells()`'s `itertools.product` for ranges, sigma_w, centroid, min_delta and units. If Stage 2's levels change, Stage 3's cells lose their counterparts. `read_stage3` reports these as `unpaired`, so the failure is visible but not explained. Fix: hoist the levels into one `stage2` constant that both use (unverified).

### NIT: kind strings are the carrier of identity and get parsed in three places

The factor and value are encoded into `kind` and parsed back out in three places: `read_stage2.one_at_a_time` (`kind[4:].split("=", 1)`), `stage3._report_estimate` (`c.kind[3:]…`) and `read_stage3._factor`. The plan entry could carry `factor` and `value` fields directly. Also, `stage3.plan` maps any arm other than `"person"` to `WORLD_CENTRE`, so a typo such as `"Person"` silently plans world cells.

### NIT: `read_stage2.py::main` keys some cells by kind and others not at all

The `keyed` set, the parallel `by_kind`/`rows_by_kind` dicts and the count check exist only because the three as-shipped cells (and the 128 cross cells) share a kind. A simpler structure would key everything by index, find each arm's centre once (refusing if there are zero or two), and iterate the `oat:` cells. That removes the special case, the second dict and the `str(...)` casts.

### NIT: `read_stage3` reading.csv columns mix two index spaces

`index` (taken from `reading_row`) is the Stage 2 file index for reused rows and the Stage 3 index otherwise. Likewise `kind` is `oat:…` for reused rows and `s3:…` for the rest. Both are already given unambiguously by `stage3_index` and `reused_stage2_index`. A downstream join on `index` would mix the two spaces. I saw this in run 3: row 1 has `index=132`.

### NIT: reused Stage 2 cells are not checked for grid

`read_stage3.load_planned` compares settings but not the `grid` column, and `stage3.reused` maps by settings to the *current* `stage2.cells()`. If a Stage 2 output had been run with `--shipped-grid protocol`, the extended selection would be missing and `row_of` would crash with a `KeyError` (loud, not silent). Provenance records `shipped_grid=extended`, so the committed data is fine.

---

## Checked and found sound

- **§7's reading has one owner.** `read_stage3` reads every cell through `r2.load_cell` and `r2.reading_row` and does not restate the row logic. The row-7 interpretation is stated once, in `NOTES`, with `row7_example` as a flag beside the literal row, which matches the owner's ruling in §10.
- **Plan/file mismatch is refused, not guessed.** `load_planned` refuses a file whose settings differ from the plan entry and names the differing keys, and `_file` refuses two files for one index. This is the one place cell identity is checked by settings, and it works.
- **Reuse choice is documented and correct.** When two Stage 2 cells share settings (oat E = 0 and shipped E = 0), the first one by index is reused. The run confirms 228 → 152, and the docstring says why. Reused rows carry their own seeds, derived from their Stage 2 kind; `NOTES` item 3 discloses that seeds come from the description.
- **Counterpart rule.** `counterpart_of` takes the replaced factor's value from the arm's centre file, not from a constant, so A6's world centre is respected. Every level in run 3 found a counterpart, and every counterpart's settings exist among the cross cells (person p = 20, world e = 6, place = drawn, gain_on default in both).
- **No duplicate cells in the plan.** For the current triggers, levels never overlap: 352 = 11 × 32 and `seen` dedups nothing. Any overlap that did occur would be handled.
- **Typing the triggers.** `stage3._value` converts trigger text to the field's type using `Cell`'s defaults and refuses a non-bool text for a bool field. An unknown factor raises a `KeyError`, which is loud.
- **Controls and the §5 budget.** Both readers refuse when a Stage 2 control fails, which is §6's void rule. `--estimate` runs nothing. It reports 141.2 h, which is more than a day, and §5's "the plan goes back to the owner" is met by the §10 ruling recorded in the protocol.
- **Readers do not depend on Maxim.** The stdlib readers import nothing from Maxim or numpy. `read_stage3`'s `sys.path` insert is narrow and commented, so `-I` keeps its isolation from the current directory.
