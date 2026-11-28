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

## Stage 2, online (2026-11-26)

**Correction first,** to `7be45a1`'s message: Stage 3's shards finished at 2026-11-28T00:18Z (17:18 MST on the 27th),
not 2026-11-27 at 00:18Z.

Run: `stage2.py` on the mini, 4 shards at nice 10, Maxim `0dd412e4`, then the rebalanced shards and the vendor run
(`stage2/provenance.txt`). Read by `read_stage2.py` (`stage2_read/`): **161 cells, 0 missing, both controls pass**
(`control_positive.json`, `control_floor.json`; `read_stage3.py` voids Stage 3 if either fails). The centre's pairs:
A-person 0.98/0.99; A-world 0.70/0.75, at the bottom of its grid, so a bound.

**The rows** (§7; the first row that holds is the reading):

| Cells | row 1 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| A-person, mechanism cross (64) | | 23 | 3 | 33 | 5 |
| A-world, mechanism cross (64) | | 64 | | | |
| A-world as shipped (centre and 3 shipped cells) | | 3 | | | 1 |
| one at a time from the centre (24) | 2 | 10 | | 6 | 6 |

- **A-person is limited by noise, not by Maxim's mechanisms.** In its cross, every row 3 and row 4 is at σ_w 0.4
  (23 and 3 of the 32 cells there). At σ_w 0.1 all 32 read row 5 or 6. Row 3 says our L-online-ideal (frozen first
  prototype, no cache) already fails where L-encoding passes. It is spread evenly over centroid and units (5 to 7
  cells in each of the four), so it is the online decision itself, not one mechanism.
- **Row 4 is three cells,** all σ_w 0.4 and frozen centroid (two physical, one normalized). That is too few to name a
  mechanism, so no pushback is drawn from it.
- **A-world reads row 3 in every cross cell,** and in its centre. Whether that is the online layers or the vector they
  were handed is the encoding check's question, below.
- **The game bar** (P = 20, seeds 25–49) is met in 17 of the 37 P = 20 cells that read row 5 or 6, every one at its
  own threshold pair and **none at 0.85**. All 17 are σ_w ≤ 0.1: 15 at N = 6, tight ranges (the positive control and
  the twins finding among them, at σ_w 0), one at N = 6 loose, and one at N = 10.
- **At 0.85:** row 6 cells meet the pairwise band there, but none meets the game bar there. That repeats Stage 1's
  finding at 0.85 in the online layers.

**Triggers.** 12 levels triggered (`stage2_read/triggers.json`), and the owner ruled the trigger as written (protocol
§10). Stage 3 runs 11 of them; A-world's P = 500 was not run (§10, a recorded deviation). The vendor level, A-world
`place=shared`, is crossed as its own Stage 3 run (owner, 2026-11-26).

## Stage 3, interactions (2026-11-28)

Run: `stage3.py` on the mini from 2026-11-26T21:04Z, 4 shards, plus the chain that reran the 11 formerly reused cells
(`stage3/provenance.txt`). The shards finished at 2026-11-28T00:18Z. The P = 500 cells took 4,800–9,800 s each. No log
holds an error, refusal or traceback. Copied with rsync and checked against SHA-256 sums taken on the mini (363 and
38 files, all match). Read by `read_stage3.py` without `--partial`: **352 of 352 cells, and the vendor run's 32 of
32.** Each cell is paired with its Stage 2 counterpart, the same settings with the level's factor at its centre value.

| Level (32 cells; stress 64) | row 1 | 3 | 4 | 5 | 6 | Game bar, own pair | Moved from Stage 2 |
|---|---|---|---|---|---|---|---|
| A-person N = 4 | 8 | 7 | 1 | 16 | | 0 | 3→1 in 6, 4→1 and 5→1 in 1 each |
| A-person P = 5 | | | 1 | 18 | 13 | (P = 5) | 3→5 in 6 |
| A-person P = 500 | | 16 | | 9 | 7 | (P = 500) | 5→3 in 5, 4→3 in 3, 6→3 in 1 |
| A-person name set c | | 10 | 2 | 13 | 7 | 10 | 5→6 in 6 |
| A-person name set d | | 7 | 4 | 12 | 9 | 9 | 5→6 in 8 |
| A-person and A-world, stress | 64 | | | | | 0 | row 1 by construction |
| A-world E = 0 | | 16 | | | 16 | 0 | 3→6 in 16 |
| A-world E = 20 | | 32 | | | | 0 | none |
| A-world N = 10 | | 32 | | | | 0 | none |
| A-world place fixed | | 16 | | | 16 | 0 | 3→6 in 16 |
| **vendor: A-world place shared** | | 16 | | 3 | 13 | 0 | **3→6 in 13, 3→5 in 3** |

The counts include cells flagged `row7_example` (L-shipped meets where L-online-ideal doesn't), which read their
literal row (owner, 2026-11-26) and support no claim: 8 in place fixed, 6 in name set c, 4 in N = 4 and 4 in name set d.
`ideal_fine_only` cells are counted in their row as well.

**What it shows:**
- **Noise still decides.** Every level's row 3 cells are σ_w 0.4 and every σ_w 0.1 cell reads 5 or 6, apart from
  A-world at E = 20 and N = 10, which read row 3 throughout. At P = 500, σ_w 0.1 cells read 5 or 6 (16 of 16), and
  σ_w 0.4 cells read row 3 (16 of 16) in all four mechanism combinations alike. Of those 16, 7 were row 3 in Stage 2
  already, and 9 moved down (5→3 in 5, 4→3 in 3, 6→3 in 1). So the large population brings the rest of the σ_w 0.4
  cells to the online decision's limit. It does not touch σ_w 0.1.
- **The game bar is met only by name sets c and d** (19 cells, all σ_w 0.1, N = 6), each at its own threshold pair.
  No cell meets it at 0.85. The P = 5 and P = 500 columns are computed at their own P (`stage2.py`'s note), so they
  aren't the game bar, which is P = 20's.
- **A-world leaves row 3 only where the environment says less, or says who it is.** That means E = 0, no environment
  sensors, or a place tied to each person. In the vendor case, the regulars share one place, and 16 of 32 cells read
  row 5 or 6, all σ_w 0.1. More environment (E = 20) or more person features (N = 10) keeps every cell at row 3.

## The encoding check, joined (2026-11-28)

`read_encoding_check.py` joined all 274 check cells to their run cells and reading rows: Stage 2's 82 A-world cells,
Stage 3's 160 and the vendor run's 32 (`encoding_check_read/`). **0 missing, none refused,** in 40 conditions: 10 with
no row 3, 28 whose row 3 cells all fail offline, 2 whose row 3 cells all pass. It is a labelled diagnostic: it changes
no §7 row (owner, 2026-11-26).

| Plan | row 3 cells | A-world's own vector fails offline | passes |
|---|---|---|---|
| Stage 2 | 77 | 77 | 0 |
| Stage 3 | 96 | 80 | 16 |
| vendor | 16 | 16 | 0 |

- **"Fails"** says the online layers were handed a vector that Stage 1's offline rule can't separate either. So for
  173 of A-world's 189 row 3 cells, what limits recognition is the summed person and environment vector, not the
  online decision. It is not proof that no rule could separate it: the EC picks a best match (review, bio S1).
- **"Passes" is one case:** place fixed, σ_w 0.4, both ranges (2 conditions, 16 cells). There the environment carries
  identity, and offline verification separates the vector (encoding AUC 0.965–0.974). Our L-online-ideal loses that.
  It speaks about Maxim's EC only where our clusterer stands in for it, and it doesn't separate order effects from
  transitive merging (review, bio N2).

## What this is, and isn't, for #1810

These are synthetic people in drawn places, on Maxim `0dd412e4` with pymaxim 1.3.4, and no part of them has been
reviewed yet. Nothing here is evidence for a Maxim rung (JP1's conditions aren't met: no pre-registration in Maxim,
no world). The candidate questions for #1810 are:
1. **A person encoder with its own threshold (#1810 Q3).** No online cell meets the game bar at 0.85. Where it is met
   (σ_w ≤ 0.1, mostly N = 6), its pair is 0.97/0.98 to 0.99/0.996, 0.98/0.99 in 27 of 36 cells.
2. **Summing person features with environment sensors in one world vector costs identity.** 173 of 189 A-world row 3
   cells fail offline on that vector, and only environment that says less, or says who it is, lifts them.
3. **At high within-person noise, online leader clustering is the limit,** in every mechanism combination alike, and a
   larger population makes it so where it wasn't. This is a finding about the online decision, not a pushback on a
   named Maxim mechanism.
