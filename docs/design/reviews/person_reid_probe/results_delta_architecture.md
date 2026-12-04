# Architecture delta review: the results fold, `ae52377..3370bd6` (and `5545586` for S4's deferral)

I read the diff and recomputed every count from the committed reader outputs. The scratch scripts are under `<scratchpad>/delta_arch/`. HEAD has moved to `5545586`, which folds the skipped deferral. I set S4's status from that commit too. I reran `read_stage2.py` on `5545586`'s code into scratch, and its output is byte-identical to `stage2_read/` (`diff -r`). I did not rerun the other three readers or the two guard proofs.

## 1. Fold status of my round-1 findings

| Finding | Status | Evidence |
|---|---|---|
| B1, the collapsed attribution | **fixed** | The table splits 141 / 26 / 6 / 16. I recomputed it from `attribution.csv`: 141 is Stage 2's 77 plus Stage 3's N = 10 and E = 20 at 32 each; 26 is E = 0 15 plus shared 11; 6 is 1 plus 5. Item 2 is now "supports Q3's route" and names A4. NIT-1 and SF-3 below are leftovers. |
| B2, the by-construction invariance | **fixed** | The rows note says row 3 reads no mechanism (`ideal_labels`). "Not by Maxim's mechanisms" and "alike" are gone. P = 500 says "by construction". Item 3 is "No claim". The 17 `row7_example` A-person row 3 cells, 16 of them running centroid, are verified (3 in Stage 2 plus 5, 1, 4 and 4 in Stage 3). The new "replicate" wording carries the same idea past row 3; see SF-1 and SF-2. |
| S1, selected transitions | **fixed** | Every transition list matches `counterpart_reading → reading` in both `reading.csv` files, all 11 levels, and each list sums to 32. |
| S2, A5 not reported, 5 cells left out | **fixed** | The 5-cell row is verified: centre, positive control and twins at row 5, floor at row 3, a5 at row 6. a5's worst rate is 0.0638 against 0.234 at the centre. The vendor cells 16, 18 and 19 are flagged. NIT-3 below is about wording. |
| S3, vendor qualifier | **fixed** | "the vendor's best case (§10)" now appears in both the table and the bullet. |
| S4, provenance | **fixed** | The section names both code versions with their commits, the byte-identity evidence, Maxim `0dd412e4`, the selection file, the wall time and the misstated `implementation_notes.json` sentence. |
| S4, the skipped SF-A/SF-B deferral | **fixed at `5545586` (owner's ruling, author-reported)** | See below. |
| S5, trigger count | **fixed** | `triggers.json` lists 13. `comparisons.json` has 24 one-at-a-time and 12 paired comparisons. Both verified. |
| N1 | **fixed** | The correction is gone and the headings say "run". One date label is left (NIT-4). |
| N2 | **fixed** | "Outside stress". The only σ_w 0.1 cells that don't read 5 or 6 are N = 10 and E = 20, 16 each (verified). |
| N3 | **fixed** | "medians", per-cell 0.958–0.979. |
| N4 | **partly fixed** | Controls are set aside and the counts are right: 15 cells in 8 conditions, and 34 in 10 across both stages, because Stage 2's names c and d one-at-a-time cells share a condition with Stage 3's tight cells. The breakdown sentence still counts 17 (NIT-2). |
| N5 | **fixed** | "sensed, not handed" is named, and the reviewed-versus-unreviewed scope is stated. |
| N6 | **fixed** | The provenance points to `stage2/chain_v1.sh`. |

**On S4's deferral.** At `3370bd6`, putting the deferral to the owner was the right call: its trigger had passed, so the item had to stay `open` until the owner ruled. It could not stand as `deferred`, because no new trigger had been named. At `5545586` the author reports an owner ruling of 2026-11-27 and has folded the fixes:
- SF-A: `_check_widths` refuses short and long rows.
- SF-B: `_CODE_VERSION` is hashed at import.
- NIT-C: temporary names carry the pid.
- NIT-D: stage3's NOTES say which cells record no code.

I read the code, and it does what the fold says. The owner ruling is the author's statement, and I can't see it in the tree beyond the commit message, so it should be marked as the author's in the fold table. I did not repeat the two break-the-guard proofs.

The committed `stage3/implementation_notes.json` and `stage3_vendor/implementation_notes.json` still hold the old false sentence. That is defensible, since they are run outputs, and results.md discloses it. One gap remains: the determinism delta's own fold record (`stage3_scripts_delta_determinism.md`, or its fold table) still shows these four as deferred. That review owns the deferral, so its record should point to `5545586`.

## 2. New defects in the fold's text

### SHOULD-FIX

**SF-1. results.md::"Stage 2, online" (first bullet and game-bar bullet), "Stage 3" game-bar bullet, and #1810 item 1: "replicate" is applied to L-shipped, where the mechanisms are real factors.**

`checkfile.condition` drops centroid, `min_delta` and units because they don't reach *the check's vector* (its docstring). §5 crosses those same three factors to test L-shipped, and §7 row 4 names them. So cells that differ only in them are replicates for row 3 (L-online-ideal) and for the encoding check. They are not replicates for rows 4–6 or for the game bar, which is `shipped_extended_game_bar`.

The fold still writes "counting mechanism replicates as one" for the game bar, and item 1 says "met in 10 distinct conditions". Within each condition the game bar is met unevenly. Recomputed:

| Condition | Cells meeting the game bar |
|---|---|
| Stage 2 centre condition | 8 of 9 |
| Stage 2, N = 6 loose | 1 of 8 |
| Stage 3 names c, tight | 7 of 8 |
| Stage 3 names c, loose | 3 of 8 |
| Stage 3 names d, tight | 6 of 8 |
| Stage 3 names d, loose | 3 of 8 |

Failure scenario: Maxim reads "the game bar is met in 10 conditions" as robust across its EC mechanisms. In loose ranges it is met in 1 to 3 of the 8 centroid × `min_delta` × units combinations. One seed set per cell can't tell whether that spread comes from seeds or from mechanisms. That is the same kind of overclaim B2 removed, now pointing the other way.

Fix (counts verified; prose unverified): keep "replicate" for row 3 and the encoding check only. Report the game bar as k of n per condition, as in the table above, and call the three factors "mechanism combinations" wherever L-shipped is read.

**SF-2. results.md::"Stage 2, online", first bullet: a crossed factor's effect is attributed to seeds.**

"At σ_w 0.4, 9 of the 32 replicates are not row 3, so the row varies with the seed there." Those 32 cells span four conditions, ranges × P {20, 100}. Their row 3 counts are:

| σ_w 0.4 condition | Row 3 cells |
|---|---|
| tight, P = 20 | 1 of 8 |
| loose, P = 20 | 6 of 8 |
| tight, P = 100 | 8 of 8 |
| loose, P = 100 | 8 of 8 |

All 9 non-row-3 cells are at P = 20. P, and probably ranges, drives the row. Seed variation shows only within a single condition.

Failure scenario: a reader takes the P effect for noise, and that undercuts Stage 3's correct P = 500 bullet, where a larger population brings the σ_w 0.4 cells to row 3.

Fix (verified from `stage2_read/reading.csv`): give the four per-condition counts above. Say the row varies with seed within tight, P = 20, and with P across conditions.

**SF-3. results.md::"The encoding check, joined", the "This is what Maxim's own record predicts" bullet: the prediction is applied past its scope.**

I checked the source at `0dd412e4`. `encoder.py:736` and the L11 bake-off row say "A4 stability COLLAPSES at N=6 … not the best arm below N=12". The E = 0 cells carry 6 sensors, so the quote fits them. The place-shared cells carry 6 + 6 = 12 sensors (`e=6`, `n=6` in `attribution.csv`), which is at L11's N = 12 edge, where it makes no prediction. L11's metric is also stability, not verification AUC.

Failure scenario: #1810 is told that Maxim's record predicts all 26 cells. 11 of the 26 fall outside what that record covers.

Fix (unverified prose): "consistent with Maxim's N = 6 bake-off for the E = 0 cells; the 11 shared-place cells carry 12 sensors, at the edge of L11's range". Add the same qualifier to #1810 item 2's "Maxim's N = 6 bake-off predicts this".

### NIT

- **NIT-1. results.md::"The encoding check", the 26-cell bullet.** The four median pairs are taken per condition over all 8 σ_w 0.4 cells, so they include the 6 cells that also fail ungained. For shared, loose, only 3 of those 8 cells are among the 26: over the 3 cells the medians are 0.895 / 0.983, against the 0.892 / 0.981 quoted. Fix (verified): "per condition, over its 8 σ_w 0.4 row 3 cells".
- **NIT-2. results.md::"Stage 2", game-bar bullet.** "All are σ_w ≤ 0.1: 15 at N = 6, tight ranges, one at N = 6 loose and one at N = 10" adds up to 17 and includes the σ_w 0 controls the previous sentence set aside. Fix (verified): "All 15 are σ_w 0.1: 13 at N = 6 tight, 1 at N = 6 loose, 1 at N = 10."
- **NIT-3. results.md::"Stage 3", Flags.** "They contradict Maxim's recorded A5 finding" reads as evidence against Maxim. §5's label, and line 20, mean that these cells run the combination Maxim's config says not to use. Fix (unverified): "run in the combination Maxim's record advises against (A5), labelled as §5 requires". Note also that §5 scopes A5 to A-person, and extending it to A-world is the notes' rule.
- **NIT-4. results.md::"The encoding check, joined (2026-11-28)".** This is the only heading left without "run" and a time zone.

## Checked, nothing found

- Every Stage 3 table row, both transition lists, and the flag counts: 8 row 4 and 3 row 5 `ideal_fine_only` in Stage 3, 3 and 5 in Stage 2; 22 `row7_example` in Stage 3. All verified.
- P = 100: no cell meets the game bar (0 of 64). P = 500 at σ_w 0.1: 7 cells move 5 → 6 and none move down. Every Stage 3 row 3 cell outside N = 10 and E = 20 is at σ_w 0.4.
- Pairs 0.97/0.98 to 0.99/0.996.
- The A4 comment and L11 row exist at `0dd412e4` as quoted.
- One owner per contract: the fold adds no contract. It cites §5, §7 and §10 and `implementation_notes` instead of restating them.
- Replay completeness: results.md now names commits, the Maxim revision, the selection file and the wall time. Seeds are given as "seeds 25–49 / from each cell's index" elsewhere in the file, which satisfies §8.
