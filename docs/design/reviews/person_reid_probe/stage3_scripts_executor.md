# Executor review: Stage 2 reader, Stage 3 generator and Stage 3 reader (re-ID probe)

**Reviewed:** `git diff 9f8f381..HEAD -- spikes/person_reid_probe/` (d745e86, 5d1b6c4, 3e239ce, d4b83a0, e10215b): `read_stage2.py`, `stage3.py`, `read_stage3.py`. I read them against protocol §5–§7 and §10, with `stage2.py`, `stage1.py` and `population.py` as context.

**What I ran** (outputs only under `<scratchpad>/review_s3_exec/`):
- `read_stage2.py` on all 160 committed Stage 2 cells. It reproduces the 12 triggered levels exactly. The committed `stage3/triggers.json` is those 12, minus world `p=500`, with person `p=500` moved to the end, as the ruling says.
- `stage3.py --estimate` on the committed triggers: 352 cells, 11 reused, 341 to run, 141.2 h. That matches the ruling's 235 h minus about 94 h.
- `stage3.plan` and `stage3.reused` through a helper script. Every planned cell differs from its arm's centre only in the five CROSS fields and its level. The 11 reused cells are the one-at-a-time cells (world `e=0` maps to 152, the one-at-a-time cell, not 155, the as-shipped cell).
- `read_stage3.py --partial` on that plan (11 reused cells read). The strict read refuses with 341 missing.
- One real Stage 3 cell: person `p=5`, shard 5/31, 50 seeds, 43 s, run alone. Rerunning it resumes ("done already"), and `read_stage3` reads it from Stage 3's directory with counterpart 52.
- Refusal tests:
  - A Stage 2 file placed as planned cell 0 is refused, naming `n` and `units`.
  - A failed floor control in a copy of Stage 2 voids the read.
  - A file with the right settings but a wrong `grid` column is accepted (F5).
- My own scripts: the selections behind each reading, alternative readings, counterpart coverage, and Stage 1 key coverage for every planned cell.

## Findings

### F1. BLOCKER: `read_stage2.py::row_of`, row 3 compares two layers read on different threshold grids

**What the code does.** Row 3 is "L-encoding meets; L-online-ideal doesn't".
- The L-encoding half comes from Stage 1's `row_fine`, which uses the fine selection (0.500–0.999 in 0.005 steps).
- The L-online-ideal half is `cell.ideal.bars["extended"]`: the coarse §5 grid plus 0.996–0.999.

The code's own NOTES say "Rows 3 and 4 compare both layers on the extended selection (A4: like with like)". That holds for row 4 (ideal against shipped), not for row 3 (encoding against ideal).

**Failure scenario.** A cell whose L-online-ideal meets the band at 0.92–0.935 reads row 3, "online leader clustering is the limit", because the extended grid has nothing between 0.90 and 0.95. Row 3's "Next" column is a finding to Maxim about the EC's online decision, so a grid artefact becomes an outward claim.

**Evidence** (my script over the 160 committed cells):
- Of the 32 person cells reading row 3, 8 have the ideal's `meets_band_fine = True` in their own Stage 2 files.
- Reading the ideal on its fine selection, as L-encoding is read, moves 3 of them to row 4 and 5 to row 5.
- Those 8 include 7 of the 8 `row7_example` cells (6, 14, 18, 22, …). Cell 6, for example:
  - ideal extended pair 0.90/0.95 fails (miss 0.2375 at 0.95);
  - ideal fine pair 0.93/0.935 meets.

  So the "L-shipped meets where L-online-ideal doesn't" anomaly the results are to explain is mostly this mismatch.
- Going the other way, reading Stage 1 on its protocol grid (`row_protocol`) moves 31 of the 32 person row-3 cells, and 32 of the 77 world row-3 cells, to row 1.

So the person row-3 region exists only under this mix of grids.

**Fix (needs the owner's ruling, unverified as a reading).** Read row 3 with L-encoding and L-online-ideal on one selection. The ideal's fine selection is already in every Stage 2 file, and A4 keeps both online layers on extended for row 4. The alternative is Stage 1 on extended. At minimum, flag each affected cell. The counts above are verified by script.

### F2. SHOULD-FIX: `read_stage2.py::reading_row` drops Stage 1's `row_flip`

**Failure scenario.** All 64 cross cells at σ_w = 0.4, and their Stage 3 descendants, sit on Stage 1 conditions with `row_protocol = 1` and `row_fine = 3+`. Stage 1's own results flag those conditions ("48 cells read row 1 on the protocol grid…, flagged"). `reading.csv` carries only `stage1_row`, so the Stage 2 and Stage 3 maps show these cells as solid row 3/5 readings with no sign that the grid alone decides whether they are row 1.

**Evidence.** For condition (6, tight, 0.4, twins, no stress, a) and its loose-range twin, `stage1_selected.csv` has `('1', '3+')` on both layers, and none of the other Stage 2 conditions flips.

**Fix (unverified).** Also emit Stage 1's `row_protocol` and `row_flip` per cell.

### F3. NIT: `read_stage2.py::reading_row`, `maxim_a5` is tied to the reading row, not to the pair read

§5's A5 is "a gain-on … cell at a threshold other than 0.85".
- Cell 158 (`a5:person-gained`) exists to test A5. Its shipped extended pair is 0.85/0.90, yet it gets `maxim_a5 = False` because it reads row 6.
- World row-1 cells (stress), read at moved pairs, are also unflagged.
- The flag can't mark the cell §5 names.

### F4. NIT: `read_stage2.py::paired` pools both arms

Each crossed factor's `readings_first_to_second` counts A-person and A-world pairs together (for example, `sigma_w: 5->3: 27, 6->3: 4, 3->3: 32`). §7 reads A-world "in a column of its own". The split can be recovered from `reading.csv`, but the summary the results will quote mixes the arms.

### F5. NIT: `read_stage3.py::load_planned` and `stage3.py::main` refusals that can't fire

- **The grid isn't checked.** A Stage 3 cell file whose `grid` column reads `0.7,0.8` is read without complaint (tested). Only the settings are compared.
- **The plan isn't checked against the triggers.** `stage3_cells.json` is trusted: it isn't compared with `stage3.plan(triggers.json)`, so a truncated plan reads as complete.
- **The ruling's level is not reported.** `triggers.json`'s `not_run` (world `p=500`) never reaches `levels.json`, although the ruling says it is reported as triggered and not crossed.
- **Resume checks only the grid.** In `stage3.py`, a file already at a cell's index and kind from an earlier plan order is skipped as "done already". Every cell of a level shares a kind, so a reordered plan can leave a cell holding another combination's results. `read_stage3`'s settings check catches this later, loudly, so it is low risk.

### F6. NIT: `read_stage2.py::NOTES`, "Stage 1 has no P" is wrong

Stage 1 ran at P = 100 (`stage1.py` notes: "Stage 1 uses P = 100"). Offline pairwise rates are close to P-independent in expectation, but the note should say rows 1 and 2 are read at P = 100.

### F7. NIT: `read_stage2.py::row_of`, row 6 sits behind row 4

A cell whose shipped `at_0.85` pair meets the band but whose extended pair fails on the report seeds would read row 4 ("mechanisms are the limit") even though it "meets the band at 0.85". No Stage 2 cell has that combination today (there are 0 cells with ideal meets, shipped extended fails, 0.85 meets). It needs a guard or a note before Stage 3's cells arrive.

## Checked and found correct

- **Controls.** `check_controls` voids on any failed positive check (`check_at_centre_pairs`) or floor entry, in both readers. Shown by mutation.
- **Rows 4–6.** These follow the first-row rule. Rows 1 and 2 come from the Stage 1 condition key (N, ranges, σ_w, twins, stress, names); there are no conflicting `row_fine` values across a key's duplicate rows. Row 7 is literal, and `row7_example` marks exactly the 8 cells the ruling describes.
- **Trigger** (ruling of 2026-11-26):
  - It reads both members of each layer's own centre extended pair (person 0.98/0.99, world 0.70/0.75), both rates, against the centre's p10/p90 on seeds 25–49, or a change in reading.
  - Each arm is read against its own centre (A6).
  - No effect-size floor.
  - The NaN path triggers rather than passes.
  - The commit's claim that seeds alone don't trigger holds on the final data: cross copies 12 and 100 have no rates outside the range.
- **Duplicate-kind guard (d4b83a0).** Only centres and one-at-a-time cells are keyed; the three as-shipped cells are read (155 reads row 6, 156 and 157 read row 3).
- **`stage3.py::plan`.** 32 cells a level over ranges × σ_w × centroid × min_delta × units, from the arm's centre, at P = 20 unless P is the level. Duplicate removal works across levels, and person `p=500` comes last, so each shard runs its small cells first.
- **Reuse.** `reused` picks the one-at-a-time cell when the as-shipped E = 0 cell has the same settings, as its docstring says.
- **`_value`.** It parses every committed trigger to its field's type.
- **Estimate.** It finds a timing for every cell (none unknown).
- **Counterparts.** Every one of the 352 planned cells has a Stage 2 cross counterpart (the triggered factor set to the arm's centre value) and a Stage 1 condition. Reused cells pair with the cross copies of their centres (12 and 100).
- **Format agreement.** The plan's JSON values printed as strings match the Stage 2 CSV's, for floats, bools and `None`.
- **Run path.** The real run writes only at 50 seeds, appends to timing, resumes, and is read back correctly.

**Context, not a defect in this diff:**
- Every A-world extended pair, in both layers, sits at the grid's floor (0.70/0.75). The reader flags these as bounds, and the A-world trigger is read there.
- Person `names=c` and `names=d` trigger only through a 5→6 change on the 0.85-pair bar, while `b` and `e` don't. That is the rule as written and ruled.

**Author's check of F1 (not the reviewer's text):** read from the committed cell files, 8 person cells read row 3 with the ideal's `meets_band_fine = True` and `meets_band_extended = False` (6, 14, 18, 22, 30, 46, 54, 58); 5 of them, not 7, are `row7_example` cells.
