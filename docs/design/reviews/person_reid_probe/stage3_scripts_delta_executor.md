# Executor delta review: the fold of the re-ID probe's readers (Stage 2 reader, Stage 3 generator and reader)

**Reviewed:** the staged fold (`git diff --cached`, not committed): `spikes/person_reid_probe/{cellfile.py, stage2.py, stage3.py, read_stage2.py, read_stage3.py}`, protocol §10's new rulings, `stage3/triggers.json` and `stage2/stage2_cells.json`, against protocol §5–§7 and §10 and the fold's draft commit message.

**What I ran** (outputs under `<scratchpad>/delta_exec/`):
- **A complete Stage 2**, from a copy of the 160 committed cells plus cell 160 (`oat:place=shared`). The author's cell 160 (current `stage2.py`, hash `9e38bcc9…`) is byte-identical to the wire reviewer's independent rerun. (The copy in `delta_arch/s2` differs in every row and has no timing line; I took it to be that reviewer's mutation and didn't use it.)
- **`read_stage2.py`, strict, partial and full.** Strict on the committed directory refuses, naming 160; `--partial` reads 160 with `partial: true`; the full 161-cell read triggers the committed 11 run levels plus the two `not_run` levels, as a set, and nothing else.
- **The row change, by my own script** recomputing the old rule from `reading.csv`: exactly 8 cells change (6, 14, 18, 22, 30: row 3 → 5; 46, 54, 58: row 3 → 4); row 7's examples go from 8 (6, 10, 14, 18, 22, 26, 30, 34) to 3 (10, 26, 34). No one-at-a-time or centre reading changes, so the trigger set is invariant under the ruling.
- **`stage3.py --estimate`**: 352 cells, 145.2 h, none unknown. It refuses a partial reader directory, `not_run` with an entry missing, a level also in `not_run`, and a centre value as a level.
- **`stage3.plan`** is identical, in order and settings, to the mini's old-code listing (352 entries). The 11 cells sharing settings with Stage 2 (1, 33, 65, 97, 129, 164, 196, 228, 260, 292, 321) all have `seed_for` different from their Stage 2 twins. The 68 mini cells ran at 0.477 of the estimate, matching §10's 0.48.
- **Migration of the mini's directory**: the old listing refuses loudly; with it moved aside, `stage3.py --indices 0,2,5` writes a listing equal to the author's and resumes "done already"; `read_stage3 --partial` reads 68 cells, 284 missing, and prints `not_run`.
- **Mutations, each on a copy**: a swapped cell file is refused on resume and in the reader; a level appended to `triggered` is refused on the existing directory; an extra column inside the settings block is refused. A blank bar, an extra trailing column, a self-consistent truncation of one layer and a truncated listing are not refused (below).
- **A proposed fix tested on a copy of `cellfile.py`** (N2).

## Status of my earlier findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| F1 BLOCKER, row 3 on mixed grids | **fixed** (owner's ruling) | `row_of` reads `ideal.meets("fine")`; 8 cells move, row 7's examples 8 → 3. The grid-gap artefact now sits in row 4 instead (N1). |
| F2 SHOULD-FIX, Stage 1's flip dropped | **fixed** | `stage1_row_protocol` and `stage1_row_flip` in `reading.csv`; 64 cells at σ_w 0.4 have flip `True`. |
| F3 NIT, `maxim_a5` tied to the row | **fixed** as asked | Cell 158 carries no flag: a row-6 cell's `at_0.85` pair always contains 0.85. A flag still fires on failing cells (N4). |
| F4 NIT, `paired` pools the arms | **fixed** | Keys are `person:<factor>` and `world:<factor>`. |
| F5 NIT, refusals that can't fire | **partly fixed** | Resume checks kind and settings; `not_run` reaches `levels.json`. Open: the listing is checked only for its set of levels (N3); a self-consistent truncated layer reads (N5). |
| F6 NIT, "Stage 1 has no P" | **fixed** | NOTES say P = 100. |
| F7 NIT, row 6 behind row 4 | **fixed** (flagged) | `shipped_0.85_only`: 0 cells in Stage 2 and in the 68 Stage 3 cells. |

## New findings

### N1. SHOULD-FIX: the summaries leave `ideal_fine_only` cells unmarked, and 3 of them are row 4 only because of L-shipped's grid gap

`read_stage2.py::readings_summary` and `read_stage3.py::_levels` count row 7's examples apart but not `ideal_fine_only`. Of the cells F1 moved, 46, 54 and 58 read row 4 because L-shipped's extended grid has nothing between 0.90 and 0.95 (cell 46: ideal meets on its fine pair 0.935/0.94; shipped's pair is 0.85/0.90, which fails), and row 4's "Next" is a pushback naming the mechanism. 6, 14, 18, 22 and 30 read row 5, which is row 7's own example under A4 (cell 6: both extended pairs 0.9/0.95, shipped meets, ideal fails). In the 68 Stage 3 cells, 13 and 45 read row 4 and 43 row 5 with the flag, counted plainly. **Fix (unverified):** label `ideal_fine_only` in `readings_summary`.

### N2. SHOULD-FIX: `cellfile.py::_check_layer` accepts a blank bar where its selection exists, and the reader reads it as False

Blanking `meets_band_fine` in the ideal rows of `006_cross.csv` (a copy): the read is accepted, and cell 6 goes from row 5 to row 3 with `row7_example`. This contradicts the claim that "a bar that isn't True or False" refuses (Wire NIT 5 half fixed). **Fix (verified on a patched copy: the mutation refuses with `{'meets_band_fine': ''}`, and the full 161-cell read's `reading.csv` is byte-identical to the unpatched one):** allow `""` only when that layer's `sel_<selection>` is empty.

### N3. NIT: `read_stage3.py::load_planned` trusts the listing's per-level contents

It checks only that the set of levels equals `triggered`. A listing cut to 330 entries reads without complaint. **Fix (unverified):** check that each level has 32 entries, each combination once.

### N4. NIT: `gained_pair_above/below_0.85` fire on cells that meet nothing

75 A-world row-3 cells are flagged `gained_pair_below_0.85` at the floor 0.70/0.75; the A-world stress cell 146 (row 1, pair 0.996/0.997) is flagged `gained_pair_above_0.85`. **Fix (unverified):** restrict to rows 5 and 6, or blank at a bound.

### N5. NIT: some refusals the commit claims are narrower than stated

An extra column after `layer` is accepted (only the settings block is checked; harmless, columns are read by name). A self-consistently truncated layer is accepted: the ideal with rows above 0.95 dropped reads unchanged (bars are stored); a Stage 3 shipped layer so cut crashes with `KeyError: 0.996` instead of a named refusal. Neither reader holds a cell's grids to the plan's, and `read_stage3` doesn't hold Stage 3's shipped grid to Stage 2's.

### N6. NIT: `cellfile.py::write_listing` refuses a grown plan, and §10 leaves a ruling pending that grows it

If world `place=shared` is ruled crossed, its 32 cells can't be appended to the existing directory ("plans other cells"). A workable path: run that level into its own directory with a triggers file whose `triggered` is that level alone and whose `not_run` is the other 12; seeds come from `repr(cell)`, so they are the same; read the two directories separately. Worth a line in `stage3.py`'s docstring.

### N7. NIT: `stage2.py::run_cell` and `main` each print a line per cell

## Checked and found sound

- **The row rule**: rows 1–2 from Stage 1's fine row; row 3 on `ideal.meets("fine")`; rows 4–6 on shipped extended, row 6 at the `at_0.85` pair; `row7_example` 3 cells, `ideal_fine_only` 8, `shipped_0.85_only` 0. No cell has the ideal meeting on extended but failing on fine; possible in Stage 3 (the fine selection picks from more candidates) and worth watching, since it would read row 3 unflagged.
- **`shipped_0.85_worst` and the seed-range flag** are computed from the `at_0.85` pair's p10 and p90, as the NOTES say.
- **The trigger** is unchanged and invariant under the ruling; the committed `stage3/triggers.json` holds exactly the 13 levels as a set (11 run; `not_run` world `p=500` and `place=shared`), person `p=500` last. §10's numbers hold.
- **`stage3.py`**: the level and plan refusals, `load_triggers`, the control check before any run, no reuse, and `check_finished`.
- **`stage2.py`**: `Cell` and the centres held to `cellfile` at import; `MECHANISMS` keeps the order; `place=shared` refuses unknown rules, still draws `fixed`, and an independent rerun of cell 160 is byte-identical.
- **`read_stage3.py`**: counterpart refusal; `not_run` and code versions reported.
- **`cellfile.py`**: stray, duplicate, torn layer, unknown layer, disagreeing settings, non-v1 or out-of-order listing all refuse; writes are atomic.
- Housekeeping: the author's scratch directories hold break-test mutations (`fold/s3m/stage3_cells.json` entry 5 `units: "x"`); refused correctly, but regenerate before reuse.

**Author's notes (not the reviewer's text):**
- Folded now (readers only): N1 (`readings_summary` labels `ideal_fine_only`; the person cross reads `3: 20, 3 (row7_example): 3, 4 (ideal_fine_only): 3, 5: 28, 5 (ideal_fine_only): 5, 6: 5`); N4 (the flags need rows 5 or 6 away from a bound; none fire in Stage 2); N3 (`read_stage3` refuses uneven levels or a repeated cell; a 330-entry listing is refused); N5's Stage 2/Stage 3 shipped-grid match.
- Deferred to the post-run fold, before the final Stage 3 read (each edits `cellfile.py`, `stage2.py` or `stage3.py`, whose hashes the running cells record): N2 (the verified fix), N5's per-layer grid check against the plan, N6's docstring line, N7.
- The scratch break-test directories are not inputs to anything committed.
