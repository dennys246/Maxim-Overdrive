# Bio-faithful integration review: the re-ID probe's Stage 2, Stage 3 and joined encoding check (`7f21055..c2f8ded`)

**Read:** Maxim at `0dd412e4`, via `git show`; the commit is present in the clone. Read there: `similarity/encoder.py` (`_sensor_embed`, `_normalize_value`, `SensorEncoderConfig`, `encode_sensors`), `similarity/ec.py` (`pattern_complete_or_separate`, `frozen_centroid_modalities`) and `docs/limits/l11_sensor_dilution.md`. Between `0dd412e4` and `b90800e`, `encoder.py` changes only in the offline model-load path, and no plan or `DECISIONS.md` change touches person identity, the sensor threshold or world-channel weighting (I grepped the diff).

**Overdrive side:** `spikes/person_reid_probe/stage2.py` (`ideal_labels`, `build_stream`, `_environment`, `shipped_labels`) and `encoding_check.py` (its layers). Data: `stage2_read/`, `stage3_read/` and `stage3_vendor_read/reading.csv`, `encoding_check_read/attribution.csv` and `stage2/cells/000_centre.csv`. Every count below comes from Python run over those committed files.

**Overall:** the description of Maxim's mechanisms is accurate. Two of the three candidate questions for #1810 draw conclusions the committed data contradicts.

## Findings

### B1. BLOCKER: `results.md` §"The encoding check, joined", and §"What this is…" Q2, blame "summing with environment" for cells where the cause is Maxim's A4 gain, and 16 of the cells have no environment at all

**The claim:** "for 173 of A-world's 189 row 3 cells, what limits recognition is the summed person and environment vector." Q2 repeats it: "Summing person features with environment sensors in one world vector costs identity."

**What `attribution.csv` shows for those 173 cells:**

- **141 cells (E = 6 or 20, place drawn):** the Maxim-free `features` layer also fails. That layer is Stage 1's Euclidean rule, with the environment included. So the cause is upstream of `_sensor_embed`: an environment redrawn uniformly per encounter is noise with respect to identity, under any similarity.
- **16 cells at E = 0:** there are no environment sensors (`_environment` makes `cell.e` columns; `build_stream` adds no `env_*` keys).
- **16 vendor cells (`place=shared`, E = 6, static environment):** in both these groups, `features` passes and `encoding_ungained` passes in 26 of 32 cells. Only the gained encoding fails.
- **AUC, gained against ungained:** 0.924 vs 0.992 (E = 0, tight, σ_w 0.4), 0.896 vs 0.982 (E = 0, loose), 0.925 vs 0.994 (vendor, tight) and 0.890 vs 0.983 (vendor, loose).

So in 32 cells, among them the #1810 vendor's own best case, what loses identity is `gain_modalities = {"world"}` applied to a 6-feature person block. That is a named Maxim mechanism.

**Failure scenario:** Maxim gets told "summing costs identity". That misses the mechanism its own record predicts. `SensorEncoderConfig`'s comment says A4 "COLLAPSES" stability at N = 6, and L11's N = 6/8 bake-off row says "A4 is a many-sensor tool". Maxim might then answer with per-channel grouping, which L11 already measured as "near-useless alone".

**Proposed fix (unverified wording; the counts are verified from `attribution.csv`):** split the claim in three.
- (a) **Environment that changes between encounters:** in 141 cells it costs identity under any metric, Maxim-free `features` included. That is the probe's construction, not `_sensor_embed`. Say that every environment sensor is redrawn per encounter, which is the worst case (encoding-check delta S2).
- (b) **Gain on `world` over a small person block:** in 32 cells it lowers separability (AUC about 0.99 → 0.92), where the raw features and the ungained embedding separate. This agrees with Maxim's own N = 6 bake-off row. It is evidence for the route in #1810 Q3 (a person path outside `world`'s gain), not a new pushback.
- (c) **Drop "summed person and environment" for the E = 0 cells.**

Q2 should cite L11's dilution law and its note that per-type channels are "worth doing for a separate reason", so it doesn't present L11 as a new finding.

### B2. BLOCKER: Q3 ("online leader clustering is the limit … in every mechanism combination alike") is contradicted by Maxim's own EC in the same data

Row 3 is decided on L-online-ideal. `stage2.py::ideal_labels` takes no input from `centroid` or `min_delta`, and `units` changes nothing once ranges are declared. Two consequences:

1. **"Spread evenly over centroid and units … so it is the online decision itself, not one mechanism"** (Stage 2), and **"in all four mechanism combinations alike"** (Stage 3, P = 500), are true by construction. Those factors never reach the layer that decides row 3. The cells are replicate draws of one condition, so the spread is no evidence about mechanisms.
2. **What Maxim's EC (L-shipped) actually does in A-person's row 3 cells:** it meets the band in 17 of 63 (3 in Stage 2, 14 in Stage 3; these are the `row7_example` cells). 16 of those 17 use a **running** centroid. Among running-centroid A-person row 3 cells in Stage 3, Maxim's EC meets the band in 13 of 21. In A-world `place=fixed`, all 8 row 7 cells are running-centroid too.

So at σ_w 0.4, Maxim's running-mean centroid often escapes the limit our frozen-first-prototype clusterer hits. That fits the averaging account the draft itself cites (Burton et al. 2005).

**The owner's ruling** (row 7 literal, "support no claim") cuts both ways. Those cells can't support a claim for Maxim, but a claim to Maxim that they contradict can't stand either.

**Failure scenario:** Maxim gets a "finding about the online decision" when the data shows its shipped online decision, with its own default centroid for a new modality, doing better than our reference.

**Proposed fix (unverified wording; counts verified from the `reading.csv` files):** scope Q3 to L-online-ideal ("a frozen-first-prototype leader clusterer, not Maxim's EC, is the limit at σ_w 0.4"). State beside it that Maxim's running-centroid EC meets the band in 17 of those cells. Remove "in every mechanism combination alike" and the Stage 2 "not one mechanism" inference, or say they hold by construction. The order-effects vs transitive-merging caveat (encoding-check N2) should go into Q3 itself; at present it sits only in the encoding-check bullet.

### S1. SHOULD-FIX: Q1 doesn't cite Maxim's own threshold record, and leaves out the comparison that makes it sharp

**What Maxim already records:**
- **The 0.85 default is provisional.** `SensorEncoderConfig.pattern_threshold`'s comment says it was tuned for interoception and "Phase 0+ work will retune this once we have cluster-purity data".
- **A measured scaled threshold.** L11 records `1 − 0.30/N` at "100% signal separation AND 100% noise rejection, N=6…80". That is 0.95 at N = 6.

**What the centre cell shows (verified, `stage2/cells/000_centre.csv`, shipped layer):** at 0.95, false-match is 0.027, miss 0 and non-twin merge 0.31. So the pairwise band is met well and the game bar is not. The game bar needs about 0.98 (merge 0.06).

**Why it matters:** this is the useful point for Maxim. Maxim's own scaled rule is enough for pairwise verification, but not for the per-person merge that a population of regulars needs. The bar that drives Q1's 0.98 is the game's per-person merge criterion (owner, 2026-11-25), not a pairwise rate, and Q1 doesn't say so.

**Proposed fix (unverified wording):** cite both Maxim items. Give the 0.95 numbers. Say the pair is driven by the per-person merge bar.

### S2. SHOULD-FIX: Q1's 36 cells include controls and replicates, and the noise scale isn't stated

- **Controls:** the 36 include the positive control and `finding:positive-twins`, both at σ_w 0, where a pass is designed in.
- **Replicates:** 19 are the Stage 3 mechanism cross of name sets c and d, one feature condition under 8 mechanism settings each. Counting them as cases repeats the encoding check's S4 problem on the reader's side.
- **Noise scale:** "σ_w ≤ 0.1" and "high within-person noise" (Q3) are fractions of the between-person SD, which Q1 and Q3 never say. Online, only 0.1 and 0.4 were crossed, so nothing locates the transition between them. Calling 0.4 "high" is a judgement no source in the protocol supports. For appearance, within-person variability is commonly reported as comparable to between-person variability (Jenkins et al. 2011; unverified here, not read). The working region may therefore be an optimistic corner, not "high noise" failing.

**Proposed fix (unverified):** report the distinct conditions that meet the game bar, with controls removed. Give σ_w's definition. Say no online run lies between 0.1 and 0.4. Replace "high" with the number.

### S3. SHOULD-FIX: the vendor result is stated without its "best case" ruling, and the "isn't for" list leaves out §B

- **Stage 3 bullet:** "In the vendor case, the regulars share one place, and 16 of 32 cells read row 5 or 6." The owner's ruling (protocol §10) says `shared` is static and so the vendor's *best* case, since in #1810's scenario the world channel changes (the fire is put out). The table's game-bar column shows 0 even there. A reader of the bullet alone could take it that the vendor case works at σ_w 0.1.
- **"What this is, and isn't":** it should also say that only the SensorEncoder route was tested, not §B's own encoder, and that perception wasn't tested (protocol §1). Q1 maps to #1810 Q3, and the route is half of what that question asks.

**Proposed fix (unverified):** add "its static best case; the game bar isn't met" to the bullet, and one clause naming the untested route.

### N1. NIT: the A5 cell isn't reported, though protocol §5 requires it

Protocol §5 says the A5 cell "is run and reported, and labelled". `a5:person-gained` (Stage 2 index 158) read **row 6**. With gain on and threshold 0.85, it meets the band well (worst 0.064), against 0.234 ungained at 0.85, but fails the game bar. It is technically gain at the unchanged threshold, so it isn't A5's "moved threshold" contradiction. Still, it bears directly on Q1: the question is whether a person path needs its own threshold, or whether gain at 0.85 gets the pairwise band. The new sections never mention it. (Verified, `stage2_read/reading.csv`.)

### N2. NIT: Stage 2 "every row 3 and row 4 is at σ_w 0.4"

This is scoped to the cross, and it holds there. Stage 2 also has one σ_w 0.1 A-person row 3 cell, but it is `control:floor`, where row 3 is the expected outcome. Fine as written. I flag it only so that no later summary generalizes the sentence to "all A-person row 3".

## Checked and sound

- **`_sensor_embed` and the cache.** Described correctly: low/high SHA bases per name, summed, range-aware normalization, gain `(|v−0.5|·2)^3` only for `gain_modalities`, and the zero vector returns `None`. `encode_sensors`' delta gate is per (agent, modality), keyed on raw values and ranges identity; the protocol's units point stands.
- **The EC decision.** `pattern_complete_or_separate` takes the best match at or above the threshold, or makes a new node, with a running mean unless the modality is frozen. "Leader clustering" is a fair name for it, given the B2 scoping.
- **Defaults.** `world` sits in the default `frozen_centroid_modalities` and is gained. A6's "as shipped" cell (frozen, physical, `min_delta` 0.05, gained) matches.
- **The probe's own settings.** It sets `pattern_threshold`, `gain_modalities` and `frozen_centroid_modalities` explicitly (`stage2.py::shipped_labels`), as §3 requires.
- **Numbers spot-checked against the CSVs; all match.** The 36 game-bar cells and their pairs (27 at 0.98/0.99, 8 at 0.99/0.996, 1 at 0.97/0.98), none meeting at 0.85. The A-world shipped rows (centre 3; E 0/6/20 → 6/3/3). The encoding-check totals (189 row 3, 173 fail, 16 pass, in `place=fixed` only, gained AUC 0.965–0.974).
- **Correction-first.** The 7be45a1 timestamp correction leads the section, as CLAUDE.md requires.
- **Ledger.** The JP1 statement (no Maxim pre-registration, so no rung evidence) is correct and keeps game runs off Maxim's ledger.
- **Searched Maxim at `b90800e` for newer plans:** "re-identif", "person identity", "person encoder" and "1810" in `docs/plans` and `DECISIONS.md`. The hits are in archived and persona plans and `agent_backed_entities.md`, none on the sensor path. The draft's §2 search at `0dd412e4` stands.
