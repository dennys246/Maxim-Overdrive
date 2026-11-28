# Person re-identification probe: results

Protocol: `protocol.md`, frozen at `c9b3070`. Maxim: a local clone at `0dd412e4`, detached, with its own venv
(core dependencies only; numpy 2.5.5). Nothing in this file changes the protocol.

## Step 0, feasibility (2026-11-25)

`spikes/person_reid_probe/step0.py`, run as `<maxim-clone>/.venv/bin/python -I spikes/person_reid_probe/step0.py`:

```text
1 person modality accepted: True
2 same person completes: True; different person separates: True
3 no socket opened: True (a socket would have raised)
4 files written: none
5 deterministic partition: True [0, 0, 1, 0]
```

Reading: the `"person"` modality is accepted by `SensorEncoder.encode_sensors` on a fresh `EntorhinalCortex` with no
runtime, ATL or NAc. One person's frames complete and a different person separates, at threshold 0.95. Nothing opened
a socket, including at import, and nothing was written under the temporary HOME or working directory. Two runs gave
the same partition. Step 0 passes; Stage 1 may start.

## Stage 1, offline geometry (2026-11-25)

Run: `spikes/person_reid_probe/stage1.py` at `0829865`, with the probe's Maxim venv, `-E -s -W error`, `nice 15`.
860 cells × 50 seeds, exit 0, about 3 h 30 min (14.6 s a cell, not the 8.5 s timed beforehand). Thresholds were
selected on seeds 0–24 and every rate below is a median over seeds 25–49. The positive control (miss 0 at σ_w = 0)
is an assertion in the run, and it passed. The floor control is online and runs in Stage 2.

Files in `stage1/`: `stage1_selected.csv` (the selected thresholds of every cell and layer, and each cell's row at
0.85), `implementation_notes.json`, `reference.json` and `run.log`. The full CSV (189,200 rows, 53 MB) is too large
for the tree. It is kept outside it, sha256 `03b1b7e8…a1eb6ec`, and a rerun at `0829865` reproduces it.

Two selections are reported, as the implementation notes declared before the run (C1). **Protocol** is the frozen
§5 grid. **Fine** is 0.500–0.995 in steps of 0.005. That note, written before the run, reads §7 on the fine
selection and flags each cell where the protocol grid's reading differs. The fine reading is the declared one.

### The map, rows 1 and 2

Main cross, 600 cells (N {4, 6, 10} × ranges × σ_w {0, 0.05, 0.1, 0.2, 0.4} × twins × stress × name sets a–e):

| Condition | Cells | Row 1 (protocol / fine) | Row 2 | 3+ (fine) |
|---|---|---|---|---|
| clothing stress | 300 | 300 / 300 | 0 | 0 |
| no stress, σ_w ≤ 0.1 | 180 | 0 / 0 | 0 | 180 |
| no stress, σ_w 0.2 | 60 | 8 / 0 | 0 | 60 |
| no stress, σ_w 0.4 | 60 | 50 / 10 | 0 | 50 |

The name sets made no difference (62 / 0 / 58 for each set), so Maxim's hashed bases aren't a factor at these N.

1. **Clothing stress is row 1 everywhere, even at N = 10.** When every return encounter redraws hue and clothing
   lightness, the features layer misses 0.41–0.85 of returns at its best threshold, with false-match 0.40–0.85. At
   N = 10 those two features are 3 of 11 sensors (hue is two), and that's enough. The encoding's miss is within
   0.04 of it everywhere. This is ours: equally weighted features let a changed coat outvote a body. Stage 1 can't say
   whether clothing-free features survive stress, because the ablations and subsets ran without stress.
2. **Row 2 never holds in the main cross.** Wherever the raw features meet the human band, Maxim's encoding meets
   it too. Row 2 holds in 5 of 260 ablation and subset cells under the fine selection. All five are loose ranges,
   σ_w 0.4 and twins, and the margins are narrow: the encoding's lower pair member has false-match 0.21–0.29, against
   the features layer's 0.17–0.20.
3. **48 cells read row 1 on the protocol grid and 3+ on the fine one.** All 48 are σ_w 0.2–0.4 without stress. The
   features layer's best pair falls between the protocol grid's 0.05 steps (0.82/0.825 against 0.80/0.85, say). That
   is the grid's spacing, not the features. Their declared reading is the fine one, 3+, and they are flagged.

So offline, Maxim's encoding doesn't limit person features against the pairwise human band. The limits are ours:
clothing that changes, and the noisiest viewing (N = 4, loose ranges, σ_w 0.4).

### The game bar: two findings, the first about the bar itself (superseded by the rerun below)

**Correction first.** The game bar I recommended can't be met in any twins cell, by construction. A twin is its
partner plus 0.25 SD of clipped jitter (§4), less than the frame noise at σ_w ≥ 0.25 and close to it at 0.1. The
selected thresholds merge twin pairs in nearly every cell (twin false-match median 1.0, and at least 0.8 in 91% of selected rows; 0.3–0.9 only at σ_w 0.05). At P = 20 the subsets hold two
whole twin pairs, so 4 of 20 people (0.20) merge however good everything else is, against a bar of 0.10. I didn't
check that when I proposed the bar.

- **Twins:** encoding meets the game bar in 0 of 300 main cells, the features layer in 20 (σ_w ≤ 0.05, where twins
  still separate). Every ablation and subset cell ran with twins, and none meets it. The tight σ_w = 0 cells sit
  exactly at the 0.20 floor.
- **No twins, no stress:** the features layer meets it in 87 of 150 cells, the encoding in 57. The encoding needs a
  higher threshold to separate as well (at σ_w 0.1, d′ 2.2–3.6 against the features layer's 3.4–6.2, at nearly equal AUC), and at that
  threshold per-person merge runs higher. Examples at σ_w 0.1, name set a:

| N, ranges | features: pair, merge_p20 | encoding: pair, merge_p20 |
|---|---|---|
| 4, tight | 0.935/0.94, 0.12/0.10 | 0.99/0.995, 0.22/0.12 |
| 4, loose | 0.945/0.95, 0.31/0.25 | 0.99/0.995, 0.63/0.35 |
| 6, tight | 0.93/0.935, 0.02/0.00 | 0.99/0.995, 0.02/0.00 |
| 6, loose | 0.94/0.945, 0.07/0.04 | 0.99/0.995, 0.23/0.06 |
| 10, tight | 0.915/0.92, 0.00/0.00 | 0.99/0.995, 0.00/0.00 |

- **The encoding's selection hits the top of the grid** in 157 main cells (fine pair 0.99/0.995; every one at
  σ_w ≤ 0.1). The encoding numbers there are bounds: a threshold above 0.995 might do better. Stage 1's pairwise
  verdicts don't depend on it, since those cells meet the band already. The game bar does.

### At Maxim's default threshold, 0.85

The encoding's false-match at 0.85 is 0.32–0.81 without stress or twins (name set a, σ_w 0.1 and 0.4), and per-person
merge at P = 20 is 1.00 in every one of those cells. Miss is 0. At the shipped default, everyone a vendor sees is one
person. That's the offline basis for #1810 Q3's question about a person-specific threshold. It is read against §7
only in Stage 2, where the online layers run.

### The diagnostics

Best-of-3 is far kinder than the single first-frame prototype under stress and high σ_w, for example N = 6 tight
σ_w 0.4: miss 0.075 first-frame, 0.0025 best-of-3. That gap is what a frozen single prototype costs, and Stage 2
measures it online. AUC is nearly equal across the layers in every cell (within 0.016). d′ is lower for the encoding in every cell
without stress, and within 0.09 of the features layer under stress.
The encoding preserves the ranking and compresses it toward cos 1.

### What this changes before Stage 2

Two questions for the owner, neither of which changes a frozen bar unless the owner rules:
1. **The game bar and twins.** Either the bar keeps counting twin merges (and twins cells always fail it, which is a
   true statement about look-alikes and appearance alone), or it is read on non-twin people with twin confusion
   reported beside it. As written it measures the population's design in those cells.
2. **The fine grid's top.** Extending it above 0.995 (0.996–0.999) for Stage 2 would turn 157 bounds into
   measurements. It would be an amendment to the declared deviation, recorded before Stage 2 runs.

### Superseded in part (2026-11-25)

The owner ruled amendments A1 (the game bar on non-twin people) and A2 (the fine grid to 0.999) in `protocol.md` §10.
Stage 1 is rerun under them through the shared-machine waiter. The game-bar counts and the 157 cells at the grid's top
above are replaced by the rerun's section below. The rerun reproduces the old rates at every old threshold (two
cells checked, 440 rows, no difference), but A2 widens the search, so a fine pair can move and so can its reading.
The review measured one that does (N = 4, tight, σ_w 0.05, twins: 0.99/0.995 becomes 0.997/0.998 and the game bar
flips from fail to pass). Every reading is recomputed by the rerun, none carried over. The top steps are 0.001
apart, a fifth of the steps below, which favours a pair there; each selected pair's width is reported.
A correction: an earlier version of this section called the protocol grid's reading the frozen one. The note declared
before the run reads §7 on the fine selection, and the text now says so. This run, too, went straight to `nice 15`
instead of the waiter §8 names.

## Stage 1 rerun under A1 and A2 (2026-11-26)

**Correction first.** The first run's section says the encoding "needs a higher threshold to separate as well, and at
that threshold per-person merge runs higher". The rerun shows that was mostly the grid stopping at 0.995. With the
top extended, the encoding's merge in the example table is within 0.03 of the features layer's in five of six rows
(N = 4 loose: 0.28/0.23 against 0.31/0.25, where it read 0.63/0.35); N = 4 tight is the exception, 0.22/0.12 against
0.12/0.10. It fails the game bar where the features layer passes in 4 of 150 twin-free cells, not 30.

Run: `spikes/person_reid_probe/stage1.py` at `a08971c` (unchanged through `d7ec179`, which `run.log` stamps),
through the shared-machine waiter, 860 cells × 50 seeds, exit 0, about 2 h 40 min. Files in `stage1_a1a2/`:
`stage1_selected.csv` (as before: every selected row, and each cell's protocol-grid row at 0.85),
`implementation_notes.json`, `reference.json` (identical to the first run's) and `run.log`. The full CSV (196,080
rows, 75 MB) is kept outside the tree, sha256 `c5cff7ef…c7116`.

**What reproduces.** All 189,200 rows of the first run are bit-identical in the rerun (30 rate columns, AUC and d′);
the rerun adds the rows at 0.996–0.999 and the non-twin merge columns. No band or well verdict changed in any cell
or layer, so the map of rows 1 and 2 above stands: 310 main cells read row 1 and 290 read 3+, row 2 holds in the same
5 ablation and subset cells, and the same 48 main cells flip between the grids.

**The game bar** (fine selection, both pair members, P = 20, main cross without stress, 150 cells a column):

| | features, no twins | features, twins | encoding, no twins | encoding, twins |
|---|---|---|---|---|
| first run | 87 | 20 | 57 | 0 |
| rerun (A1, A2) | 87 | 87 | 83 | 83 |

- **A1 works as ruled.** A twins cell now reads like its twin-free counterpart (298 of 300 encoding verdicts agree).
  Twin confusion beside it, median twin false-match at the selected pair: 0.45–0.50 at σ_w 0, 0.70–0.80 at 0.05,
  1.0 from 0.1 up. Counting everyone, P = 20 merge in twins cells at σ_w 0.05–0.1 is 0.20; outside twins, 0.00.
- **A2 flipped 26 encoding cells to pass, every one on a pair 0.001 wide** (11 at 0.997/0.998, 10 at 0.998/0.999, 5 at
  0.995/0.996). The uneven top steps favour such pairs (A2 delta review), so these 26 passes test about a fifth of
  the threshold robustness the others do; `sel_fine_width` marks them.
- **Where the layers differ:** the encoding fails and the features layer passes in 8 cells, N 10 loose σ_w 0.2 (the
  encoding's lower member merges 0.18–0.28, against 0.09–0.10) and N 4 loose σ_w 0.05 (0.11–0.17 against 0.06–0.08).
  The encoding never passes where the features layer fails.
- **Where both fail:** N = 4 from σ_w 0.1, N = 6 from 0.2, and N = 10 at 0.4 (features also pass 2 of 5 N 10 loose
  cells at 0.2; the encoding passes only N 10 tight there). The game bar is met at σ_w ≤ 0.1 with N ≥ 6, and below
  that noise at N = 4.
- **At P = 100** (300 cells, twins included): features 141, encoding 109; by σ_w 0 / 0.05 / 0.1 / 0.2 / 0.4,
  features 60 / 50 / 29 / 2 / 0 and encoding 50 / 40 / 19 / 0 / 0.

**The top of the grid.** Of the 157 cells whose encoding pair sat at 0.99/0.995, 28 keep it, 94 move to a pair inside
the new steps and 35 sit at the new top, 0.998/0.999. Those 35 are all σ_w ≤ 0.05 (σ_w 0 at N 4 and at N 6 loose;
σ_w 0.05 at N 4 loose) and all meet the game bar at P = 20; they are still bounds. Ten of them (N 4, loose, σ_w 0)
fail it at P = 100: at 0.998, 14–19% of 100 noise-free people share a cluster. Four features over physical-limit
ranges compress so far toward cos 1 that 0.999 doesn't separate a hundred people.

**Example table, replaced** (σ_w 0.1, name set a, no twins, P = 20 merge at the pair's members):

| N, ranges | features: pair, merge | encoding: pair, merge | d′ features / encoding |
|---|---|---|---|
| 4, tight | 0.935/0.94, 0.12/0.10 | 0.99/0.995, 0.22/0.12 | 4.0 / 2.5 |
| 4, loose | 0.945/0.95, 0.31/0.25 | 0.996/0.997, 0.28/0.23 | 3.4 / 2.2 |
| 6, tight | 0.93/0.935, 0.02/0.00 | 0.99/0.995, 0.02/0.00 | 4.9 / 3.0 |
| 6, loose | 0.94/0.945, 0.07/0.04 | 0.995/0.996, 0.06/0.04 | 4.1 / 2.6 |
| 10, tight | 0.915/0.92, 0.00/0.00 | 0.99/0.995, 0.00/0.00 | 6.1 / 3.6 |
| 10, loose | 0.945/0.95, 0.00/0.00 | 0.995/0.996, 0.00/0.00 | 5.0 / 3.0 |

The encoding's d′ is lower in every row while its merge is the same: d′ assumes Gaussian scores, and the encoding's
are squeezed toward 1. A threshold cares about ranking (AUC, within 0.016 everywhere), which the encoding keeps.

**At 0.85, unchanged:** non-twin merge at P = 20 is 1.00 in every cell checked (name set a, σ_w 0.1 and 0.4, with
and without twins), miss 0, false-match 0.32–0.81.

**For Stage 2:** its shipped grid runs to 0.999 (A4), so the online layers meet the same top. Where an online pair
sits at 0.998/0.999 it is a bound, and the Stage 2 section reports it as one.

## Stage 2, online (run 2026-11-26)

Run: `stage2.py` on the mini, 4 shards, Maxim `0dd412e4` (pymaxim 1.3.4), then the rebalanced shards and the
vendor cell (`stage2/provenance.txt`). Read by `read_stage2.py` (`stage2_read/`): **161 cells, 0 missing, both
controls pass** (`control_positive.json`, `control_floor.json`; `read_stage3.py` voids Stage 3 if either fails).
The centre's pairs: A-person 0.98/0.99; A-world 0.70/0.75, at the bottom of its grid, so a bound. σ_w is
within-person noise as a fraction of each feature's between-person SD (§4). The online stages cross only 0.1 and
0.4, so nothing here places a transition between them.

**The rows** (§7; the first row that holds is the reading). Row 3 is decided by L-online-ideal (frozen first
prototype, no cache) against L-encoding. It reads none of centroid, `min_delta` or units (`stage2.py::ideal_labels`),
so a row 3 cell says nothing about Maxim's mechanisms. Only rows 4 to 6 read L-shipped.

| Cells | row 1 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| A-person, mechanism cross (64) | | 23 | 3 | 33 | 5 |
| A-world, mechanism cross (64) | | 64 | | | |
| A-world as shipped (its centre and 3 shipped cells) | | 3 | | | 1 |
| one at a time from the centre (24) | 2 | 10 | | 6 | 6 |
| A-person centre, the two controls, A5, the twins finding (5) | | 1 (floor control) | | 3 | 1 (A5) |

- **In A-person's cross, every row 3 and row 4 is at σ_w 0.4,** and every σ_w 0.1 cell reads 5 or 6. For row 3,
  cells that differ only in centroid, `min_delta` or units are replicates (`checkfile.py`): row 3 reads none of them,
  so its spread over them (5 to 7 cells each) is uninformative. For rows 4 to 6 and the game bar they are real
  factors, the mechanism combinations, since L-shipped reads them. At σ_w 0.4 the row follows P and ranges: row 3 in
  1 of 8 cells at tight ranges and P = 20, 6 of 8 at loose and P = 20, and 8 of 8 at both ranges at P = 100.
- **Three row 3 cells are `row7_example`** (A-person cross, σ_w 0.4): L-shipped meets the band where our L-online-ideal
  doesn't. They read their literal row (owner, 2026-11-26) and support no claim, for or against Maxim.
- **Row 4 is three cells, and all three are `ideal_fine_only`.** Their ideal meets the band on the fine selection
  only, so their row 4 rests on L-shipped's extended grid, which has no threshold between 0.90 and 0.95. No row 4
  cell here, or in Stage 3 (8 cells, all `ideal_fine_only`), escapes that gap. So the probe holds no evidence for a
  pushback on a named mechanism. Five row 5 cells are `ideal_fine_only` too.
- **A-world reads row 3 in every cross cell and in its centre.** The encoding check, below, asks why.
- **The game bar** (P = 20, seeds 25–49) is met in 17 of the 37 P = 20 cells that read row 5 or 6. Without the positive
  control and the twins finding (both σ_w 0) that is 15 cells, all σ_w 0.1, each at its own threshold pair and
  **none at 0.85.** By condition (mechanism combinations met of those run): the centre's condition 8 of 9, N = 6
  loose 1 of 8, and 1 of 1 in each of N = 10, no twins and name sets b to e. At P = 100
  (§7 reports it against the bar too), 0 of 64 cells meet it.
- **A5** (§5): the `a5:person-gained` cell, gain on at 0.85, reads row 6. It meets the band well (worst rate 0.064,
  against 0.234 ungained at 0.85) and fails the game bar. It is gain at the unchanged threshold, so not the
  gain-plus-moved-threshold combination A5's record says never to use.

**Triggers and comparisons.** `stage2_read/triggers.json` lists 13 levels: §10's 12, then `world place=shared`
after the vendor cell ran. Stage 3 crosses 11 of them, the vendor level is its own run, and A-world's P = 500 was not
run (§10, a recorded deviation). All tested comparisons are in `stage2_read/comparisons.json`: 24 one at a time and
12 paired, triggered or not (§5).

## Stage 3, interactions (run 2026-11-26 to 2026-11-28 UTC)

**Provenance.**
- **Two code versions.** 341 cells ran at `d4b83a0` (`stage3.py` from 2026-11-26T21:04Z). The 11 cells Stage 2 used
  to share were rerun on its own seeds, and the 32 vendor cells ran too, both on `probe_v1`, which holds `03a31b7`'s
  files (`stage3/provenance.txt`; `stage2/chain_v1.sh` ran the reruns). The one exception is `read_stage2.py`
  (sha256 `0e67ac1b…`), an uncommitted version that matches no commit. Stage 3 reads only its `triggers.json`, to
  check the plan's levels, and that file's levels, centre pairs and counts equal the committed `stage2_read/`'s
  (compared on the mini, 2026-11-27). So it changes no cell. Both files are committed as the mini held them: `stage3/probe_v1/read_stage2.py` and its
  output `stage3/probe_v1/read2_triggers.json` (sha256 `bc6a7f7e…`).
- **The versions agree:** cells 53 and 134 are byte-identical across them and across machines
  (`reviews/person_reid_probe/stage3_scripts_delta_determinism.md`, (2); `stage3_scripts_delta_wire.md`).
- **The run itself:** Maxim `0dd412e4`, selection file `stage1_a1a2/stage1_selected.csv` (identical to the mini's).
  The longest shard ran 27.2 h and finished at 2026-11-28T00:18Z. The P = 500 cells took 4,839–9,763 s each. No log
  holds an error, refusal or traceback.
- **What the files misstate:** both `implementation_notes.json` files say every cell's timing line records its
  code's sha256. That is false for the 341 cells at `d4b83a0`, whose `code` column reads "unrecorded".
- **The copy:** rsync from the mini, checked against SHA-256 sums taken there (363 and 38 files, all match).
- **Read by `read_stage3.py` without `--partial`:** 352 of 352 cells, and the vendor run's 32 of 32. Each cell is
  paired with its Stage 2 counterpart: the same settings, with the level's factor at its centre value.

| Level (32 cells; stress 64) | row 1 | 3 | 4 | 5 | 6 | Game bar, own pair |
|---|---|---|---|---|---|---|
| A-person N = 4 | 8 | 7 | 1 | 16 | | 0 |
| A-person P = 5 | | | 1 | 18 | 13 | not the bar (P = 5) |
| A-person P = 500 | | 16 | | 9 | 7 | not the bar (P = 500) |
| A-person name set c | | 10 | 2 | 13 | 7 | 10 |
| A-person name set d | | 7 | 4 | 12 | 9 | 9 |
| A-person and A-world, stress | 64 | | | | | 0 |
| A-world E = 0 | | 16 | | | 16 | 0 |
| A-world E = 20 | | 32 | | | | 0 |
| A-world N = 10 | | 32 | | | | 0 |
| A-world place fixed | | 16 | | | 16 | 0 |
| A-world place shared, the vendor's best case (§10) | | 16 | | 3 | 13 | 0 |

**Every move from the Stage 2 counterpart** (counterpart row → row, `read_stage3.py`'s output):
- **N = 4:** 3→1 ×6, 4→1, 5→1, 5→3 ×4, 6→3, 4→3, 3→3, 4→4, 5→5 ×16.
- **P = 5:** 3→5 ×6, 5→6 ×10, 3→6, 4→5, 4→6, 4→4, 5→5 ×11, 6→6.
- **P = 500:** 5→3 ×5, 4→3 ×3, 6→3, 3→3 ×7, 5→6 ×7, 5→5 ×9.
- **Name set c:** 5→6 ×6, 5→3 ×2, 4→3 ×2, 3→4, 3→3 ×6, 4→4, 5→5 ×13, 6→6.
- **Name set d:** 5→6 ×8, 5→3 ×2, 3→4 ×2, 6→4, 4→6, 3→5, 4→3, 3→3 ×4, 4→4, 5→5 ×11.
- **E = 0, place fixed:** 3→6 ×16, 3→3 ×16 each.
- **E = 20, N = 10:** 3→3 ×32 each.
- **Place shared:** 3→6 ×13, 3→5 ×3, 3→3 ×16.
- **Stress:** every cell →1.

**Flags.**
- `row7_example` cells read their literal row and support no claim: 8 in place fixed, 6 in name set c, 4 in N = 4
  and 4 in name set d.
- All 8 row 4 cells and 3 row 5 cells are `ideal_fine_only`.
- The 3 row 5 cells in place shared are `gained_pair_above_0.85`, the gain-on, moved-threshold combination §5 labels
  A5. They run the combination Maxim's record says never to use, labelled as §5 requires (`implementation_notes.json`
  labels every A-world row away from 0.85 so). They meet the pairwise band at σ_w 0.1 and fail the game bar, so they
  say nothing against A5's stability finding.

**What it shows:**
- **σ_w decides the row, and the level then shifts it.** Outside stress, every σ_w 0.1 cell reads 5 or 6, except in
  A-world at E = 20 and N = 10, which read row 3 throughout. Every row 3 cell outside those two levels is at σ_w 0.4.
  - **P = 500** brings all 16 of its σ_w 0.4 cells to row 3 (9 moved down, 7 were row 3 already), across all eight
    centroid × `min_delta` × units combinations. The spread across them is uninformative by construction, as in Stage 2. At σ_w 0.1 it moves 7 of
    16 cells from 5 to 6 and none down.
  - **N = 4** also moves 6 cells down to row 3, and 8 to row 1.
  - **Name sets c and d** lift some cells (5→6 in 6 and 8) and lower others (4 and 3 cells down to row 3).
- **The game bar is met only in name sets c and d** (σ_w 0.1, N = 6), in 7 of 8 mechanism combinations at tight
  ranges and 3 of 8 at loose for set c, and 6 of 8 and 3 of 8 for set d. Each meets it at its own pair,
  0.98/0.99 or 0.99/0.996. No cell meets it at 0.85. P = 5 and P = 500 compute it at their own P (`stage2.py`'s note),
  so it isn't the bar there.
- **A-world leaves row 3 only at σ_w 0.1, and only where the environment says less or says who someone is:** E = 0,
  a place fixed per person, or one shared place. With a shared place, 16 of 32 cells read 5 or 6. That is the vendor's
  static best case (§10): in #1810's scenario the place changes between encounters. It still meets the game bar in no
  cell. More environment (E = 20) or more person features (N = 10) leaves every cell at row 3.

## The encoding check, joined (read 2026-11-28 UTC)

`read_encoding_check.py` joined all 274 check cells to their run cells and reading rows. That is Stage 2's 82 A-world
cells, Stage 3's 160 and the vendor run's 32 (`encoding_check_read/`): **0 missing, none refused,** in 40
conditions. It is a labelled diagnostic and changes no §7 row (owner, 2026-11-26). It asks of each A-world row 3
cell whether its vector passes Stage 1's offline rule on three layers: the normalized features, the ungained
embedding and the gained one.

| Row 3 cells (189) | features | ungained embedding | gained embedding | Where |
|---|---|---|---|---|
| 141 | fail | fail | fail | Stage 2's 77; Stage 3's E = 6 drawn place (N = 10, 32) and E = 20 (32) |
| 26 | pass | pass | fail | E = 0 (15) and place shared (11), all σ_w 0.4 |
| 6 | pass | fail | fail | E = 0 (1) and place shared (5), σ_w 0.4 |
| 16 | pass | pass | pass (AUC medians 0.965 and 0.974) | place fixed, σ_w 0.4 |

- **The 141 fail before Maxim's encoder.** The normalized features themselves don't separate. In this probe every
  environment sensor is redrawn per encounter from 4 uniform places. To a person's identity that is noise under any
  metric, and the check's notes say it is "not a measured scene". These cells describe our scenario, not Maxim's
  fusion.
- **In 26 cells only Maxim's gain breaks separation.** The features and the ungained embedding pass; the gained
  embedding, `gain_modalities = {"world"}`, fails. By condition (σ_w 0.4, 8 row 3 cells each), the gain-only cells
  are 8 of 8 at E = 0 tight, 7 of 8 at E = 0 loose, 8 of 8 shared tight and 3 of 8 shared loose. In shared loose
  most cells already fail ungained. Median AUC over the 26, gained against ungained: 0.928 vs 0.993 (E = 0, tight),
  0.892 vs 0.982 (E = 0, loose), 0.924 vs 0.992 (shared, tight), 0.895 vs 0.983 (shared, loose, 3 cells).
  - **At E = 0 (15 cells), `world` holds the 6 person features alone.** This is consistent with Maxim's N = 6 record:
    `SensorEncoderConfig`'s comment at `0dd412e4` says A4's stability "COLLAPSES" at N = 6, and L11's bake-off row
    says A4 "is not the best arm below N=12".
  - **In place shared (11 cells), `world` holds 12 sensors:** 6 person features plus 6 static environment sensors,
    each drawn once per cell. At N = 12 the bake-off has A4 as the best arm, so N doesn't explain these cells. The
    closer Maxim record is L11's range-declaration finding: "rest-at-extreme range declarations make the gained
    background maximally loud (event cos 0.926 — blind)". A static environment away from 0.5 keeps its gain while
    person features near their range centre are suppressed. That mechanism isn't measured here.
  - Maxim's records measure cluster stability, and the probe measures verification AUC. So "consistent with" is as
    far as either goes.
- **In 6 cells the ungained embedding already fails where the features pass** (E = 0: 1; shared: 5). These are the
  only cells where Maxim's ungained `_sensor_embed` loses what the features hold, which is L11's dilution geometry at
  A0. They are too few to read further.
- **Place fixed at σ_w 0.4 passes offline** (2 conditions, 16 cells; per-cell AUC 0.958–0.979). There the environment
  carries identity, and our L-online-ideal loses what offline verification finds. That speaks about Maxim's EC only
  where our clusterer stands in for it, and doesn't separate order effects from transitive merging (review, bio N2).
  Maxim's EC met the band in 8 of these 16 cells (all running centroid, the `row7_example` cells in Flags).

## What this is, and isn't, for #1810

**What it isn't.**
- This is synthetic people in drawn places, on Maxim `0dd412e4`. It is evidence for no Maxim rung: JP1's first
  failing condition is "sensed, not handed", since the features are handed over perfectly by design (§1). Nor is
  there a pre-registration in Maxim.
- Only the `SensorEncoder` route was tested, not fabric §B's own encoder, and perception wasn't tested at all.
- The protocol and readers were reviewed; this write-up's review is `reviews/person_reid_probe/results_*.md`.

**The candidate points** for #1810:
1. **A person threshold set by a per-person merge bar, not the pairwise band (#1810 Q3).**
   - **What Maxim already records:** the 0.85 default was tuned for interoception, to be retuned "once we have
     cluster-purity data" (`SensorEncoderConfig.pattern_threshold`'s comment). L11 recorded a scaled threshold,
     1 − 0.30/N, in a pairwise synthetic measurement: "100% signal separation AND 100% noise rejection, N=6…80". It was
     superseded as `world`'s mitigation, but at N = 6/8 the bake-off had it ahead of A4 (primary 0.88 against 0.62), and
     L11 still calls it "the retirement path". The probe's A-person pairs are on the ungained path, so they test that
     kind of threshold, not A5.
   - **At the person centre:** at 0.95 (that rule at N = 6), L-shipped's false-match is 0.027 and its miss 0, so it
     meets the pairwise band well. But its non-twin merge at P = 20 is 0.31. The game bar needs about 0.98 (merge
     0.06).
   - **In short:** this repeats L11's own lesson, that "pairwise synthetic measurement did not reveal it. Only the
     full metric" did, here on a per-person merge bar. Maxim's scaled rule is enough for pairwise verification, but
     not for a population of regulars: the threshold has to go from 0.95 to about 0.98. The game bar is met in 10
     conditions across both stages, all σ_w 0.1, at pairs 0.97/0.98 to 0.99/0.996, and never at 0.85. Within a
     condition it holds in 1 to 8 of the mechanism combinations, so how robust it is across Maxim's EC settings is
     unsettled.
2. **The world gain costs a person block its identity.** In 26 A-world cells the raw features and the ungained
   embedding separate people, and `world`'s A4 gain doesn't.
   - In the 15 cells with no environment sensors, that is consistent with Maxim's N = 6 record.
   - In the 11 shared-place cells (12 sensors), it is consistent with L11's finding that gain makes a background
     away from neutral "maximally loud". That is the vendor-relevant case, unmeasured as a mechanism.

   It supports Q3's route, a person path outside `world`'s gain, rather than being a new pushback. L11's own warning
   joins it to item 1: splitting a channel "shrinks per-channel N, which loosens `1 − k/N`", so a person path needs
   its own threshold.
3. **No claim about Maxim's online decision.** Row 3 is our frozen-first-prototype clusterer, not Maxim's EC. Where
   Maxim's EC was read on the same cells, it met the band in 17 A-person row 3 cells, 16 of them with a running centroid. Those are
   the `row7_example` cells, so they support no claim either. What stands is only that at σ_w 0.4 our reference
   clusterer fails, and that order effects and transitive merging aren't separated.
