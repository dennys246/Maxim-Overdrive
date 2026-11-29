## Executor delta review: `ae52377..3370bd6` (the results fold)

I recomputed the numbers from `stage2_read/`, `stage3_read/`, `stage3_vendor_read/`, `encoding_check_read/attribution.csv`, `stage2/cells/000_centre.csv`, the provenance files, and Maxim at `0dd412e4`. I wrote nothing to the repository.

**Correction to my own round 1 first:** none needed. Every round-1 count the fold relies on still reproduces.

### 1. Status of my round-1 findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| B1 | **fixed** | The encoding-check table is split 141 / 26 / 6 / 16, and `attribution.csv` reproduces each split and each "Where" cell. Q2 became item 2, "world gain hurts a small person block", and no longer blames summing for the E = 0 and shared cells. (See new S1: the medians quoted for the 26 are taken over a different set of cells.) |
| S1 | **fixed** | "At σ_w 0.1 it moves 7 of 16 cells from 5 to 6 and none down." Reproduces. |
| S2 | **fixed** | "Every move from the Stage 2 counterpart" lists all 11 levels. All of them match `counterpart_reading→reading` exactly. |
| S3 | **fixed** | Stage 2: 3 of 3 row 4 cells and 5 row 5 cells are `ideal_fine_only`. Stage 3: 8 of 8 row 4 and 3 row 5. Both reproduce. |
| S4 | **fixed** | The 3 Stage 2 `row7_example` cells are reported (A-person cross, σ_w 0.4, running). Reproduces. |
| S5 | **fixed** | The cells are now called replicates. "9 of the 32 replicates are not row 3" reproduces, and P = 500 spans 8 combinations (verified). (See N1 on "holds by construction".) |
| S6 | **fixed** | 13 levels explained, `place=shared` last. Comparisons are 24 one-at-a-time and 12 paired, which matches `comparisons.json`. |
| N1 | **fixed** | "AUC medians 0.965 and 0.974" (I get 0.96495 and 0.97435); per-cell range 0.958–0.979. |
| N2 | **fixed** | "Outside stress." |
| N3 | **fixed** | P = 100: 0 of 64 cells meet the bar, on either pair. |
| N4 | **fixed** | The 3 vendor row 5 cells are labelled `gained_pair_above_0.85`. (See new N2 on how they are worded.) |
| N5 | **fixed** | "at nice 10" is gone. |
| N6 | **fixed** | The column reads "not the bar (P = 5 / P = 500)". |

### 2. Numbers the fold added or changed

**Reproduced exactly:**
- **Stage 2 table.** The new 5-cell row: floor control row 3, centre / positive / twins row 5, A5 row 6. Total 161.
- **A5 cell (index 158).** `read_at` is `at_0.85`; worst rate 0.0638 against the centre's 0.234; game bar False. So "gain at the unchanged threshold" is right.
- **Game bar.**
  - Stage 2: 15 cells in 8 conditions with the controls and the twins finding set aside.
  - Stage 3: 19 cells in 4 conditions, at pairs 0.98/0.99 or 0.99/0.996.
  - Both stages: 34 cells in 10 conditions. Stage 3's name sets c and d at tight ranges are the same conditions as Stage 2's `oat:names=c/d`. All 34 are at σ_w 0.1, at pairs 0.97/0.98 to 0.99/0.996.
- **#1810 item 1, the centre at 0.95 (L-shipped).** False-match 0.0266, miss 0, non-twin merge 0.3125. At 0.98, merge 0.0625. 1 − 0.30/6 = 0.95.
- **#1810 item 3.** 17 A-person row 3 cells where L-shipped meets the band (3 in Stage 2, 14 in Stage 3), 16 of them running centroid. All 17 are `row7_example`.
- **Stage 3 "σ_w decides".**
  - Every row 3 cell outside E = 20 and N = 10 is at σ_w 0.4.
  - N = 4 moves 6 cells to row 3 and 8 to row 1.
  - Name sets c and d move 4 and 3 cells down to row 3.
  - Place shared: 16 of 32 cells read 5 or 6, all at σ_w 0.1, and 0 meet the game bar.
- **Provenance.** 341 cells carry `code` "unrecorded", and 11 + 32 carry `cellfile.py:fdc180f7`. The `implementation_notes.json` sentence about timing lines is quoted correctly. The byte-identity claim for cells 53 and 134 is what `stage3_scripts_delta_determinism.md` (2) records.
- **Maxim at `0dd412e4`.**
  - `SensorEncoderConfig` (encoder.py) says the 0.85 threshold was tuned for interoception and will be retuned ("Phase 0+ work will retune this"). It also says "at its actual scale (N=6) A4's stability COLLAPSES 0.97 -> 0.62".
  - `l11_sensor_dilution.md` has the 2026-09-01 row "`1 − 0.30/N` → 100% … N=6…80", the bake-off row "A4 is a many-sensor tool", and the scaled threshold struck as superseded. All quoted accurately.

### 3. New findings

#### S1. SHOULD-FIX: the AUC medians attributed to "the 26 cells" are taken over 32 cells, and one condition is mostly not gain-only

**Location.** `results.md` › "The encoding check, joined" › "In 26 cells only Maxim's gain breaks separation".

**What the text quotes.** Medians, gained against ungained: 0.928 vs 0.993, 0.890 vs 0.982, 0.924 vs 0.992, 0.892 vs 0.981.

**What they actually are.** These are the medians over all 8 σ_w 0.4 cells of each condition, so 26 + 6 = 32 cells: 0.9282/0.99345, 0.8898/0.98205, 0.92355/0.9925 and 0.89185/0.9812. Over the 26 cells the text names, E = 0 loose gives 0.8919/0.9821 and shared loose gives 0.8946/0.9828 (3 cells).

**Why it matters more than the rounding.** `check.json`'s own note says replicates are counted per condition. Read that way:

| Condition | Cells that are gain-only (features and ungained pass) |
|---|---|
| E = 0, tight | 8 of 8 |
| E = 0, loose | 7 of 8 |
| shared, tight | 8 of 8 |
| shared, loose | 3 of 8 (5 of 8 already fail at the ungained embedding) |

**Failure scenario.** A Maxim reader takes "shared, loose: 0.892 vs 0.981" as a condition where only the gain breaks separation. In that condition most cells fail before any gain is applied. Item 2 ("In 26 A-world cells … `world`'s A4 gain doesn't") goes to #1810 carrying the same overstatement.

**Fix (verified by count).** Either say the medians are per condition, over all 8 cells, or compute them over the 26. In both cases, state the per-condition split, with shared loose's 3 of 8.

#### S2. SHOULD-FIX: "probe_v1, which holds 03a31b7's files" is false for `read_stage2.py`

**Location.** `results.md` › "Stage 3, interactions" › "Provenance" › "Two code versions".

**What doesn't match.** `stage3/provenance.txt` and `stage3_vendor/provenance.txt` both record `probe_v1/read_stage2.py` as `0e67ac1b…`. At `03a31b7` that file hashes to `44a06f73…`. `0e67…` matches no committed version of `spikes/person_reid_probe/read_stage2.py` on any branch (`git log --all`). The other five modules do match `03a31b7`.

**Why it matters.** `chain_v1.sh` ran that uncommitted reader to produce `read2`, and the 11 reruns take `read2` as input (`stage3.py triggers3b.json read2 …`).

**Failure scenario.** Someone tries to reproduce the reruns from `03a31b7` and is told the code is that commit's. One input-producing file isn't, and the tree can't say what it was.

**Fix.** Name the exception: "probe_v1 holds 03a31b7's files except `read_stage2.py` (sha256 0e67…, uncommitted)". Say what the reruns read from `read2` and why that doesn't change a cell, or record the gap. The section headed "What the files misstate" is where this belongs.

#### N1. "That holds by construction" reads as if 16 of 16 at row 3 were forced

**Location.** › "Stage 3" › "σ_w decides" › P = 500.

What holds by construction is that the mechanisms can't affect row 3, because the ideal reads none of them. All 16 replicates landing on row 3 is not forced. Stage 2 shows replicates vary: 9 of 32 at σ_w 0.4 are not row 3. Suggest "the spread across combinations is uninformative by construction".

#### N2. "They contradict Maxim's recorded A5 finding" reads as an empirical contradiction

**Location.** › "Stage 3" › "Flags".

§5 and `implementation_notes.json` say the configuration (gain plus a moved threshold) runs against Maxim's guidance. The cells' data don't contradict Maxim's measurement. Suggest "are run in the configuration Maxim's A5 record says never to use".

#### N3. Stage 2's game-bar breakdown mixes populations

**Location.** › "Stage 2" › "The game bar".

The sentence is "15 cells in 8 conditions once the controls … are set aside … All are σ_w ≤ 0.1: 15 at N = 6, tight ranges, one at N = 6 loose and one at N = 10."
- The breakdown sums to 17, so it counts the controls and the twins finding.
- Without them it is 13 tight, 1 loose, 1 at N = 10, all at σ_w 0.1.

#### N4. L11's "separate reason" is quoted for something it doesn't support

**Location.** › "What this is, and isn't, for #1810" item 2.

"L11 already calls per-type channels 'worth doing for a separate reason'" leaves out what the reason is. L11 gives it as letting a sensor declare its own modality instead of using hard-coded name tuples. It also says "Just not as this limit's mitigation", and records per-type channels as "near-useless alone". A Maxim reader may take this as L11 backing a separate person path. Quote the reason, or drop the sentence.

#### N5. "Maxim's own record predicts this" stretches the record

**Location.** › "The encoding check, joined", the 26-cell sub-bullet.

The `SensorEncoderConfig` comment measures cluster *stability* at N = 6 ("noise separates, churning cluster identity"). The probe measures verification AUC between people. The two are consistent, but the record doesn't predict the AUC result directly. "Consistent with" is the defensible wording.

#### N6. Item 3 counts only A-person cells

**Location.** › "What this is, and isn't, for #1810" item 3.

Place fixed has 8 more row 3 cells where L-shipped meets the band (A-world, running centroid, all `row7_example`). These are the same 16 cells the encoding check calls "passes". The encoding-check bullet "our L-online-ideal loses what offline verification finds" doesn't mention that Maxim's EC met the band in half of them. It's listed in Flags, but the bullet should cross-reference it.

### Summary

All 13 of my round-1 findings are fixed in the tree. I found two new SHOULD-FIX and six NITs, no BLOCKER:
- **S1:** the 26-cell medians are over 32 cells, and the shared loose condition is mostly ungained-fails.
- **S2:** `probe_v1/read_stage2.py` is not `03a31b7`'s file and matches no committed version.

Every other number the fold added or changed reproduces from the committed data, and so do the fold's quotes from Maxim at `0dd412e4`.
