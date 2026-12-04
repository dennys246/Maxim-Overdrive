# Stage 1 code review, delta 1: Executor lens

**Reviewed:** `spikes/person_reid_probe/` at `4760969`, against `stage1_code_review.md` (C1–C12). Each status below
comes from reading the code. **Ran:** scratch scripts that import the committed modules and call `run_seed`,
`summarize`, `_rates`, `_encounter_scores` and `_subsets` on five chosen cells with 50 seeds, and on three cells with
10 seeds for the comparisons. Output went to my own tmp dir. I didn't touch the running output or start a full run.

## Status of C1–C12

| # | Status | Read from the code |
|---|---|---|
| C1 | fixed | Both layers are also selected on a 0.005-step fine grid, with that disclosed as a DEVIATION; verdicts are written for both selections. `reading_flip` over-flags, see D3. |
| C2 | fixed | `_person_scores` takes the max over each (P, K, P, K) block, symmetrized. A pair of different people falsely matches when any encounter pair matches in either direction. The encounter-pair rate stays as a secondary column. |
| C3 | fixed, with D2 | `_encounter_scores` reshapes to (b, b-frame, a, a-frame), takes the max over a's frames, then the median over b's 3 frames. The median of 3 is ≥ t exactly when at least 2 of b's frames reach t, so b's side is §6's 2-of-3 rule. a's side is best-of-3, which §6 doesn't say (D2). |
| C4 | fixed | Disclosed. The population r is written to `reference.json`. |
| C5 | fixed | Disclosed. |
| C6 | fixed | Verified: `_subsets()` gives 20 distinct subsets, none equal to the first six. |
| C7 | open | `merge_p20` subsamples 20 of the 100 people, which keeps too few twins (D4). |
| C8 | fixed | `_verdicts` requires both thresholds of the pair to pass each bar. This matches scoring a pair by its worse member, and is disclosed. |
| C9 | fixed | Verified that it can fire: with N(0, 0.02) added to the frames of a σ_w = 0 cell, `run_seed` aborts with "the positive control failed (features)". It is checked on every seed. |
| C10 | fixed | `Cell.seed_for` hashes the cell's `repr` with SHA-256, so a seed no longer depends on the cell's position. |
| C11 | fixed | Disclosed. |
| C12 | fixed | `np.percentile` with a −1.0 sentinel, so there are no warnings. The sentinel itself is D5. |

Indexing is correct. `enc[q*k+1 : q*k+k, q*k]` is the rows of q's return encounters (b) in the column of q's first
encounter (a): each return's frames voted against the first encounter. `_merge` sets the diagonal to −∞ before the
max. A person's own encounter blocks enter `person[i, j]` only on the diagonal, which `triu_indices(p, 1)` never
reads.

## New findings

**D1 (BLOCKER). `stage1.py::_rates`, `_auc_dprime(within, person[i, j][~twin])`: AUC and d′ compare a single
encounter's score with a maximum over 50 encounter scores.** Within-person is one return encounter against the
first. Between-person is each pair of people's best of 25 encounter pairs, in both directions. The max shifts the
between distribution upward, so the AUC no longer measures separability. Medians over 10 seeds, encoding layer:

| cell | AUC as written | AUC, encounter level |
|---|---|---|
| N 4, loose, σ_w 0.4, stress | 0.181 | 0.542 |
| N 6, tight, σ_w 0.4 | 0.981 | 0.997 |

An AUC of 0.18, with d′ at −1.5, reads as "people resemble strangers more than themselves", which is wrong. §5 says
Stage 1 gives "the cos distributions, AUC and d′", and these columns can't be recomputed from the CSV. *Fix
(verified by computing it):* pass the encounter-level between scores (`enc_between`, already computed) to
`_auc_dprime`.

**D2 (SHOULD-FIX, a disclosure). `stage1.py::_encounter_scores`: on a's side, each frame of b takes its best match
over all 3 of a's frames.** That makes a's encounter a three-exemplar cluster. §6's online cluster, and
L-online-ideal's frozen prototype, hold only one. N = 6, tight, σ_w 0.4, threshold 0.97: the median miss is 0.021
as written, and 0.263 when b's frames are scored against a's first frame alone. The note calls this "§6's majority
rule", but only b's side is. Row 3's "prototypes" mechanism may legitimately own that difference, but rows 1 and 2
then read an upper bound of the offline geometry. *Fix:* disclose it as an upper bound, and write the a-first-frame
miss and false-match as diagnostic columns.

**D3 (SHOULD-FIX). `stage1.py::summarize`, `reading_flip = v_protocol != v_fine`: it fires when `meets_well` or
`game_bar` differ.** Rows 1 and 2 read "meets the band". Seen twice: N = 6, tight, σ_w 0.4 (both layers), and
N = 6, tight, σ_w 0 (encoding), where `meets_band` agrees across the two grids but the flag is True. The flag is
also per layer, while a row 1 or 2 reading needs both layers. *Fix:* a `band_flip` column for `meets_band` alone,
and the cell's row-1/row-2 reading under each selection. Both can be recomputed from the running CSV.

**D4 (SHOULD-FIX, this is C7 still open). `stage1.py::_rates`, `merge_p20`: a random 20 out of 100 people keeps
about 0.4 twin pairs on average (10 × 20/100 × 19/99). A P = 20 population with 20% twins has 2.** Merge counts
twins, so the subsample loses a twin floor that a real P = 20 has. In the N = 6, tight, σ_w 0 encoding cell, the
twin false-match is 0.9 at 0.99. A real P = 20 would put about 4 × 0.9 / 20 = 0.18 of its people in a merge from
twins alone, but `merge_p20_med` reads 0.04, and `game_bar_fine` is True. That is a wrong pass. Measured over 10
seeds against a real P = 20 draw: 0.715 against 0.800 (σ_w 0.4), and 0.380 against 0.450 (σ_w 0.1). *Fix
(unverified):* draw each subset as 18 non-twins plus 2 whole twin pairs, or draw a separate P = 20 population. No
fix is needed when twins are off.

**D5 (NIT). `twin_false_match` = −1.0 when twins are off** is written as a median of −1.0, which reads as a number.
Write it empty.

**D6 (NIT). `merge_p20` draws its subsets from the cell's generator after the frames,** so the two layers, and the
mean-of-frames diagnostic, get different subsets. The comparison between layers is not paired. It is deterministic.

## `sel_fine_at_edge`

It is True when `f_lo` is 0.500 or `f_hi` is 0.995. Ties go to the lower pair, so:
- **The top edge** is flagged only when the first minimum is the last pair. Either the score is still falling at
  0.995, which is real: N = 4, loose, σ_w 0.05, encoding has a false-match of 0.018 at 0.995 with miss 0, so its
  optimum lies above the grid. Or the first zero comes at 0.99/0.995: N = 6, tight, σ_w 0, encoding. There the flag
  says "the optimum may lie beyond", but the score is already 0, so no verdict is wrong. At σ_w = 0, ties among high
  thresholds select the *lowest* zero pair, so they don't push the flag up.
- **The bottom edge** is flagged spuriously only when the pair score is constant from 0.500 up to its minimum, a
  tie. It needs a false-match at 0.500 that equals the cell's minimum, so in practice an all-fail cell (score 1
  everywhere). None of the five cells came close: the stress cells' minimum is 0.48–0.76, at 0.75–0.98. A low-edge
  flag on a cell whose pair score is ≥ 0.20 is harmless anyway.

So the flag can't mark a cell wrongly in a way that changes a verdict. Reading it with the pair score beside it
settles which case applies.

## Verdict

**The running output is usable for the band reading of rows 1 and 2.** That covers `false_match`, `miss`,
`meets_band_*` and `meets_well_*`, read with D2 disclosed as an upper bound, and with `band_flip` recomputed from the
CSV (D3). **Don't read `auc` and `dprime` (D1), or `merge_p20` and `game_bar_*` in cells with twins (D4).** Fix D1
and D4 and rerun before those columns are used. D1 can't be recovered from the CSV.
