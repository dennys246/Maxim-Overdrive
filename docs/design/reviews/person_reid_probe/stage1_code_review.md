# Stage 1 code review: Executor lens

**Code:** `spikes/person_reid_probe/population.py` and `spikes/person_reid_probe/stage1.py`, uncommitted on
`phase1/slice2-design`. **Protocol:** `docs/design/research/person_reid_probe/protocol.md` at `c9b3070`. **Maxim:**
`<maxim-clone>` at `0dd412e4`, read only. **Ran:** `stage1.py <tmp> 3` (3 cells, 36 s, about 11 s a cell, so about
2.6 h for all 860), and scratch scripts that import the two modules and call `run_seed`, `_rates` and `cells` on
chosen cells, 25 seeds each (cell index 999, seeds 0–24). The numbers below come from those runs.

## What holds

- **The mirror is exact in structure.** `_sensor_embed` sums `(1 − v)·low + v·high` over `sorted(sensors)`, with
  `v = clamp((x − lo)/(hi − lo))`. `Embedder` reorders by the sorted key, takes the bases from Maxim's own
  `_stable_basis` (salts `low` and `high`, dim 384) and clips the same way. Ungained is right for L-encoding.
  Because the embedding is affine in `v`, the mean of the frame embeddings equals the embedding of the mean, except
  where clipping bites. The check runs on seed 0 of every cell, so it covers every name set and both range kinds.
  The bases are Maxim's, so the check catches ordering, normalization and key errors, which is what a mirror can
  get wrong. A tolerance of 1e-9 sits far above float error and far below any such error. The clip branch is
  exercised only sometimes, which is enough for `np.clip`.
- **`_rates` indexing:** the `(P, K)` reshape is person-major, matching `repeat` and `tile`. `twin_of = −1` never
  equals a person index. `between` removes same-person and twin pairs, and the upper triangle counts each pair once.
- **The `against_first` mask:** zeroed same-person entries can't produce a false match, because every threshold is
  at or above 0.50 and a zero never reaches one. Measured: the smallest cross-person cos is
  0.34, and no row's max is a zeroed entry.
- **AUC ties:** ordinal ranks bias the AUC only for ties *across* the two groups. A tie block within one group has
  the same rank sum however it is ordered. Continuous draws give no cross-group ties, and at σ_w = 0 the within
  scores are 1.0 while every between score is below it. It doesn't matter.
- **`_select`** scores only `GRID` (`[: len(GRID)]`), on medians over seeds 0–24, and `argmin` takes the first
  minimum, so a tie goes to the lower pair. `selected` can only mark protocol rows, because `lo + 1 ≤ 9`. Reported
  quantiles use `SEEDS_REPORT` only. The diagnostic grid is never selected from.
- **Cells:** 600 main (3 × 2 × 5 × 2 × 2 × 5), plus 60 ablations and 200 subset cells, so 860. The subset generator
  is re-seeded with `default_rng(6)` inside the (ranges, σ_w) loop, so every (r, s) gets the same 20 subsets. That
  is right: subsets stay comparable across conditions. No subset equals the first six features.
- **Distributions, the tight range and the loose limits** match the §4 table. The tight range comes from 10⁶ draws
  on a fixed seed, not from the seed's sample. Hue is two sensors and one feature. Stress redraws hue and clothing
  lightness on every return encounter, and the draws don't depend on which sensors are present.

## Findings

**C1 (BLOCKER). `stage1.py::_feature_sim` with `GRID`: L-features is selected on a grid that is coarse exactly where
its optimum lies, so rows 1 and 2 compare the two layers at different resolutions.** `1 − d/√n` puts L-features'
optimum between 0.69 and 0.95, where `GRID` steps by 0.05. Cosine's optimum lies between 0.96 and 0.99, where it
steps by 0.01. Here is the selected pair's score, max(median false-match, median miss), next to the best adjacent
pair on the fine diagnostic grid, on seeds 0–24:

| cell | features: grid pair → fine | encoding: grid pair → fine |
|---|---|---|
| N 4, tight, σ_w 0.4 | 0.090 → 0.033 | 0.057 → 0.039 |
| N 6, tight, σ_w 0.4 | 0.046 → 0.010 | 0.021 → 0.013 |
| N 10, tight, σ_w 0.4, stress | 0.50 (pair 0.70/0.75, the grid's floor) → 0.22 | 0.445 → 0.225 |

At N = 4, the features are *better* than the encoding on the fine grid, but worse on the protocol grid. Near the
0.10 and 0.20 bars, this bias turns row 2 ("Maxim's encoding limits person features") into row 1 ("our features
are too few"). In the stress cell, the optimum lies below the grid's lowest threshold. The transform is
the code's free choice, and it decides the outcome. I tried `1 − d²/n` (close to what cosine is for unit vectors):
it moves the N = 4 and N = 6 pair scores to 0.060 and 0.025, but the stress cell to 0.60. No transform is neutral.
*Fix (unverified):* freeze a transform with its reason before the run, and disclose it as a deviation, not as a gap
the protocol leaves open. Report each cell's grid-pair score and its fine-grid optimum for both layers, and flag a
row 1 or 2 reading that the fine grid would flip.

**C2 (BLOCKER). `stage1.py::_rates` "false_match" is a rate over encounter pairs, which is not §6's quantity, and
it reads about 4× lower.** §6 counts *pairs of different people* whose encounters share a cluster. The code takes the
mean over all K × K encounter pairs. At N = 6, tight ranges, σ_w 0.4 and threshold 0.97, the encounter-pair rate is
0.011. The share of person pairs with any encounter pair at or above the threshold is 0.040. Near the 0.10 and 0.20
bars, "meets" flips. The note discloses the definition but presents it as a reading of §6, which it isn't. *Fix
(unverified):* compute a person-pair rate (any encounter pair, the single-linkage reading, which is closest to a
shared cluster), read §7 from it, and keep the encounter-pair rate as a secondary column.

**C3 (SHOULD-FIX, a deviation). `stage1.py::run_seed`: encounters are the mean of their 3 frames, which §6's
modal-frame rule does not allow, and it changes the miss rate by two orders of magnitude.** In that same cell at
0.97, the median miss is 0.005 with averaging and 0.325 with frame 0 alone. Rows 1 and 2 are internally consistent,
because both layers average. But the offline map they draw is far more optimistic than any per-frame decision. Row 3
("L-encoding meets; L-online-ideal doesn't, so online clustering is the limit") would then credit the online
mechanism with what is really the √3 noise reduction from averaging. *Fix (unverified):* label it as a deviation,
and add a per-frame offline variant with a 2-of-3 vote, so Stage 2 has a matched reference.

**C4 (SHOULD-FIX). `population.py::_draw_bodies`: the correlations are within-sex, and the population correlations
differ from the table.** Measured on 4 × 10⁵ draws, r(height, shoulder) = 0.745, where the table says 0.5, and
r(height, stride) = 0.505, where it says 0.7. Shoulder's sex gap adds to its correlation. Stride has no sex gap, so
the height mixture dilutes it. §4 says "what matters is … the correlations", so this choice matters and is a
reading, not the table's numbers. *Fix (unverified):* say so in `IMPLEMENTATION_NOTES`, or condition stride's mean on
sex if 0.7 is meant overall.

**C5 (SHOULD-FIX). `population.py::frames`, `draw_population`: noise and twin jitter use the mixture SD, without
disclosure.** `ref.sd` is the population SD: pitch is 43.8 Hz against 20–25 Hz within a sex, height 0.094 m against
0.07 m. So σ_w = 0.4 puts 17.5 Hz of noise per frame on pitch, close to a whole within-sex SD. A literal reading of
"between-person SD" supports this, and I agree with it. But it is consequential, and the notes don't mention it. For
hue, the SD is each component's (0.707), and renormalization then drops the radial part of the noise. A twin's hue
offset is about 0.18 rad. The alternative, 0.25 of the uniform angle's SD (1.81 rad), would be about 0.45 rad.
Twins also share clothing, since §4 says "per feature". All of this is defensible. *Fix:* disclose each choice.

**C6 (SHOULD-FIX). `stage1.py::cells`: the 20 random subsets hold one duplicate.** Subsets 15 and 18 are both
`height+shoulder+hue+clothing_lightness+hair_lightness+bmi` (19 unique, verified by listing them). A summary over
the subsets counts that set twice, as if from two different draws. *Fix (unverified):* draw without repetition
(reject duplicates and the first six), then re-freeze the list and record it in the output.

**C7 (SHOULD-FIX). `stage1.py::run_seed` with P = 100: per-person merge is printed at a P that the game bar doesn't
use.** §7's game bar is at P = 20. The offline merge at P = 100 reads 0.99 at 0.95, and 0.65 even at 0.98, for N = 6,
tight ranges and σ_w 0.4, so a reader of the CSV sees the bar failed everywhere. Twins make it worse: false-match
leaves out twin pairs, but merge counts them, so at 20% twins a merge floor near 0.20 comes from twins alone. That
mismatch is itself undisclosed. The note that "pairwise rates don't depend on P" is true only because twins are left
out. Leaving them out is a further reading, since twins are different people under §6. Their weight in a pairwise
rate falls as 1/P. *Fix (unverified):* compute merge at P = 20 (subsample, or a second population), and state the twin
treatment of each metric.

**C8 (SHOULD-FIX). `stage1.py::summarize`: nothing turns a pair into a §7 reading, and the pair score is an
undisclosed reading.** `_select` scores a pair by its worse member, max over both thresholds. §3 doesn't say how a
pair's two rows combine, and neither does "meets … at the pair". In the stress cell, the pair score is 0.50 while its
better member scores 0.23. The CSV marks two rows as `selected` and leaves "meets" to whoever reads it. *Fix:* write
the pair rule into the notes, and emit one row per cell and layer with the pair's score and its meets / meets-well
verdict.

**C9 (SHOULD-FIX). `stage1.py::main`: no §6 control is checked.** §6 voids the run if L-encoding's miss at σ_w = 0
isn't 0. Stage 1 never asserts it. In theory the noiseless cells give a similarity of exactly 1, so the assertion is
cheap and catches a pipeline or indexing error. *Fix:* assert a miss of 0 at σ_w = 0 with no stress, for both layers
at every grid threshold, and abort otherwise. The all-split and all-merge edge cases are scored by `_rates` too.

**C10 (NIT). `stage1.py::run_seed`: seeding is `default_rng([idx, seed])`, a generator per (cell, seed), not "one
Generator per cell" (§5).** It is deterministic, and arguably better. But `idx` is a cell's position in `cells()`,
so any edit to the list (C6's fix) renumbers every later cell. And cells that differ in one factor (N, name set)
get unrelated populations, so the name-set factor mixes basis luck with sampling noise. *Fix:* disclose it, record a
hash of the cell list in the output, and consider common random numbers (seed from `seed` and the factors other than
features and name set).

**C11 (NIT). `population.py::reference`: the tight hue range is set to (−1, 1)**, not the 1st–99th percentile
(±0.9995). The difference is negligible. Say so in the notes.

**C12 (NIT). `stage1.py::summarize`: `nanpercentile` on all-NaN twin columns** emits a `RuntimeWarning` per cell
when twins are off (seen in the 3-cell run) and writes `nan`. There is no wrong number, but the log is noisy. Write
an empty value, or skip the statistic, when twins are off.

## Against §7 rows 1 and 2

C1 and C2 can each move a cell across the 0.10 or 0.20 bar, in opposite directions on the two layers, or for both
layers at once. C3 inflates the offline map against everything Stage 2 will measure. C7 makes the merge column look
like a game-bar failure everywhere. Most of the code reads the frozen text faithfully (the mirror, the selection rule,
the seeds, the cells). The defects sit in how the offline layers stand in for §6's metrics.

## Verdict

**Fix first.** C1 and C2 decide rows 1 and 2, and both need a choice frozen and disclosed before any result is
read. C3 to C9 are disclosures or cheap additions. They should land in the same pass, so the run is done once.
