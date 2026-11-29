# Bio-faithful integration, delta round: re-ID results fold (`ae52377..3370bd6`)

**Correction first, to my own round-1 B1.** I wrote that all 32 gain-only cells sit on "a 6-feature person block" and agree with "Maxim's own N = 6 bake-off row". That holds only for the E = 0 cells. In the `place=shared` cells, `world` carries 12 sensors: 6 person features plus 6 static `env_*` (`stage2.py::build_stream`, lines 235–256). At N = 12, L11's bake-off has A4 as the *best* arm (0.94). The fold copied my wording, so that error is now in the text (D1 below).

**What I read.** Maxim at `0dd412e4` via `git show`: `src/maxim/similarity/encoder.py` lines 705–752 and `docs/limits/l11_sensor_dilution.md` (the measurement rows, "Superseded", the bake-off, the open questions, the 09-04 trigger text). On the Overdrive side, `stage2.py` (`_environment`, `build_stream`, `shipped_labels`, the notes), `protocol.md` §5, and the three `reading.csv` files plus `attribution.csv`, recounted in Python.

## 1. Round-1 statuses (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| B1 attribution collapsed | **fixed** | The table splits the cells 141/26/6/16; I recounted every one from `attribution.csv`. The 141 are named as our redrawn-environment scenario, and E = 0 is said to have no environment. Item 2 is restated as support for Q3's route. The mis-scope it carried from my wording is D1. |
| B2 Q3 contradicted by Maxim's EC | **fixed** | Stage 2 now says row 3 "reads none of centroid, `min_delta` or units". Stage 3 says "by construction". Item 3 is now "No claim about Maxim's online decision", with 17 cells (16 running centroid; I recounted 3 + 6 + 4 + 4 `row7_example`). The order-effects caveat is in item 3. |
| S1 Q1 missing Maxim's threshold record | **fixed** in substance | Both Maxim items are cited, the 0.95 numbers are given (0.027 / 0 / 0.31) and the per-person merge bar is named. The wording of the L11 citation is a new defect (D2). |
| S2 controls, replicates, σ_w scale | **fixed** | σ_w is defined, it is stated that no online run lies between 0.1 and 0.4, and "high" is gone. My recount by condition key gives 8 conditions in Stage 2 and 10 across both stages (34 cells), matching the text. |
| S3 vendor best case, untested §B | **fixed** | The table row reads "the vendor's best case (§10)". The bullet says "still meets the game bar in no cell". "What it isn't" names `SensorEncoder` only, not §B, and no perception. |
| N1 A5 cell unreported | **fixed** | There is an A5 bullet (row 6, worst 0.064 against 0.234, game bar fails) and an A5 row in the table. |
| N2 Stage 2 row 3 scope | **rejected (no change), agreed** | I asked for no change. The sentence is still scoped to the cross. |

## 2. New findings

### D1. SHOULD-FIX: `results.md` §"The encoding check, joined" and #1810 item 2 apply Maxim's N = 6 record to 11 cells where `world` has N = 12

**Text:**
- "In 26 cells only Maxim's gain breaks separation … This is what Maxim's own record predicts. `SensorEncoderConfig`'s comment … says A4's stability 'COLLAPSES' at N = 6, and L11's bake-off row calls A4 'a many-sensor tool'."
- Item 2: "Maxim's N = 6 bake-off predicts this."

**What the source covers:**
- The comment's "COLLAPSES 0.97 -> 0.62" is about the interoception modality at N = 6.
- L11 line 50 says A4 "is not the best arm below N=12".
- At N = 12, the bake-off table has A4 at 0.94, the highest of all arms.

**Where the 26 cells sit:**
- 15 are E = 0: `world` holds the 6 person features. The citation fits these.
- 11 are `place=shared`, E = 6: `world` holds 6 person features plus 6 environment sensors. Each environment sensor is drawn uniform on (0, 1) once per cell and held static, with 0.02 jitter (`_environment`). By N, Maxim's record predicts A4 works there.

The closer Maxim record for those 11 is L11's own range-declaration finding (09-04 trigger text): "rest-at-extreme range declarations make the gained background maximally loud (event cos 0.926 — blind)". Under gain, a static environment sitting away from 0.5 weighs up to 1 per sensor. Person features near their range centre are suppressed by the cube.

**Failure scenario:**
- Maxim reads "our N = 6 row predicts this", checks N, and finds 12 in the vendor cells. Those are #1810's own scenario.
- It then dismisses the point, or answers "grow the sensor count", which L11's record says fixes it.
- The vendor-relevant point is lost: gain lets a static environment that isn't at neutral swamp a person block. That is a known L11 principle, newly shown on identity.

**Proposed fix (unverified mechanism; counts and N verified from `attribution.csv` and `stage2.py`):**
- Split the 26 into E = 0 (15, N = 6: the N = 6 row applies) and shared (11, N = 12: consistent with L11's loud-background or range-declaration finding, not with the N-scaling).
- In item 2, cite both.
- Say "consistent with" rather than "predicts". Maxim measured stability, and the probe measures AUC.
- Confirming the mechanism needs one measurement: the gained per-sensor weight of `env_*` against person features, or re-centred env ranges. It is not run.

### D2. SHOULD-FIX: #1810 item 1 mis-scopes L11's scaled threshold

**Text:** "L11 recorded a scaled threshold, 1 − 0.30/N, with full separation at N = 6–80, which its own bake-off later superseded."

**What the source says:**
- **Pairwise, not full separation.** The 2026-09-01 row is a pairwise synthetic measurement ("100% signal separation AND 100% noise rejection"). On the same bake-off, L11 says "pairwise synthetic measurement did not reveal it. Only the full metric on the real EC did."
- **Superseded only for the large-N channel.** The bake-off superseded the scaled threshold as the mitigation for `world`. At N = 6/8, Maxim's own row shows A1 (the scaled threshold) beating A4: primary 0.88 against 0.62.
- **Not discarded.** The 09-04 text still calls "the scaled threshold … the retirement path".

**Failure scenario:**
- A Maxim reader takes item 1 as "you are reviving a dead rule", when Maxim's own N = 6 data favours it at exactly the person block's size.
- The sharpest framing is lost. The probe repeats L11's own lesson, that pairwise success doesn't predict the population metric, here on a per-person merge bar. And it says how far past 1 − 0.30/N the threshold must go: 0.95 → about 0.98.

**Proposed fix (unverified wording; the quotes are verified at `0dd412e4`):**
- Write "a pairwise synthetic measurement".
- Replace "superseded" with "superseded as `world`'s mitigation; at N = 6/8 its bake-off had A1 ahead of A4 (0.88 vs 0.62)".
- Add L11's own pairwise-vs-full-metric sentence as the parallel.
- Say the probe's pairs are on the ungained path (`shipped_labels`: gain off except A5), so they are A1-type, not A5.

### D3. SHOULD-FIX: #1810 item 2's L11 quote supports a different claim than the one it is used for

**Text:** "L11 already calls per-type channels 'worth doing for a separate reason'."

**What the source says:** the separate reason is plumbing. A sensor should declare its own modality, not channel membership hardcoded in `_EXTEROCEPTIVE_ROOT_SENSORS`, and the passage ends "Just not as this limit's mitigation". The same section measures per-type channels as "near-useless alone". It measures grouping plus the scaled threshold as worse, "because grouping shrinks per-channel N, which loosens `1 − k/N` and lets noise separate".

**Failure scenario:**
- Item 2 reads as if L11 endorses a separate person path for identity reasons. It doesn't.
- L11's actual warning, that a smaller channel changes the threshold arithmetic, is the one that bears on a 6-feature person path. It goes unmentioned.

**Proposed fix (unverified):** quote the reason ("so a sensor can declare its own modality"). Add that L11 found that splitting channels shrinks per-channel N, so a person path needs its own threshold, which is item 1's point. That joins items 1 and 2 instead of leaning on a misread quote.

### D4. SHOULD-FIX: Stage 3 §"Flags" says the vendor row 5 cells "contradict Maxim's recorded A5 finding"

**What protocol §5 means:** "labelled as contradicting Maxim's recorded finding". The configuration goes against Maxim's "never combine". The `stage2.py` note says the same.

**What the fold does:** as written, it says the result contradicts the finding. A5's finding is a stability collapse (0.28 at N = 12, 0.00 from N = 30) on the full EC metric. These 3 cells meet a pairwise band at 0.95/0.96, at σ_w 0.1 and N = 12, and fail the game bar. That is consistent with harm, not evidence against it. I checked `stage3_vendor_read/reading.csv`, indices 16, 18 and 19.

**Failure scenario:** the sentence goes into #1810 and Maxim reads it as a pushback on A5 that the data doesn't carry.

**Proposed fix (verified against the CSV and protocol §5):** "They run the combination Maxim's record says never to use (A5), labelled so per §5. They meet the pairwise band at σ_w 0.1 and fail the game bar, so they say nothing against A5's stability finding."

### N1. NIT: the 6 cells that pass on features and fail on the ungained embedding are never discussed

These are 1 at E = 0 and 5 in place shared (`attribution.csv`). They are the only cells where Maxim's ungained `_sensor_embed` loses identity that the features hold. That is the L11 dilution geometry at A0, and the comment's note that "a single-sensor swing … still leaves cos≈0.83" points the same way. One sentence would do. Otherwise a reader can't tell whether they are noise or a third mechanism.

### N2. NIT: the medians are taken over a different set than the text says

The text says "In 26 cells … Median AUC, gained against ungained: 0.928 vs 0.993 …". Those medians are over each condition's 8 row 3 cells (32 in total), which include the 6 cells that fail on the ungained embedding. That is how I reproduce 0.890/0.982 and 0.892/0.981. Over the 26 cells alone they are 0.892/0.982 (E = 0, loose) and 0.895/0.983 (shared, loose). The difference is ≤ 0.005 and changes no conclusion. Either say "per condition" or recompute.

### N3. NIT: "due to be retuned" is firmer than the source

The comment says "Phase 0+ work will retune this once we have cluster-purity data from a Roy run". That retuning is conditional. Write "to be retuned once cluster-purity data exists".

## Checked and sound

- **Quotes, verbatim at `0dd412e4`:** "COLLAPSES" (`encoder.py:736`), "a many-sensor tool" (L11:50), "worth doing for a **separate** reason" (L11:96), `1 − 0.30/N` (L11:45) and its listing under "Superseded" (L11:88–89).
- **Counts:** the 141/26/6/16 split, and the 17 `row7_example` cells in A-person row 3 (16 running centroid).
- **Game-bar conditions:** 8 in Stage 2 and 10 across both stages, 34 cells.
- **A-person modality:** ungained outside A5 (`shipped_labels`, line 292).
- **Item 3:** now makes no mechanism claim. That matches the owner's ruling in both directions.
