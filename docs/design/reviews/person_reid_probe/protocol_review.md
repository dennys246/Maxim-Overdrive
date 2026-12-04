# Person re-identification probe: protocol review

**Reviewed:** `docs/design/research/person_reid_probe/protocol.md` (uncommitted). **Maxim:** every Maxim path below
is `Maxim 0dd412e4:<path>`, read through `git show` and `git grep` only.

**Method.** Read the encoder, EC, channel registry, body spec, L11 and the bake-off script; reimplemented
`_stable_basis` and `_sensor_embed` (ungained) in numpy from that source to size the geometry. Maxim was not run. Assumptions: Gaussian features, tight range = 1st–99th percentile (normalized SD 1/4.65), loose
at SD 0.08, within-person cosine against the noiseless person (frame-to-frame is lower). "Reimpl" marks its numbers.

## Claims about Maxim, checked

True: the two-basis SHA sum over 384 dimensions (`src/maxim/similarity/encoder.py::_sensor_embed`); cos ≈ 1 − 0.57/N
(`docs/limits/l11_sensor_dilution.md`); 0.85, 0.05, gain 3.0 on `{"world"}` (`SensorEncoderConfig`); A4 0.97 → 0.62
at N = 6; PRIMARY (`scripts/encoding_bakeoff.py`). The delta gate is keyed on `(agent_id, modality)`.
`encode_sensors` passes `threshold=self.config.pattern_threshold` and no `threshold_override`.
`frozen_centroid_modalities` defaults to `{interoception, audio, world}`.
`DECLARABLE_MODALITY_TAGS = {audio, world}` is enforced only when a body is parsed (`src/maxim/embodiment/spec.py`);
`encode_sensors` checks no tag, so `"person"` will be accepted. Node ids are `uuid4`.

One claim is wrong in kind. §3 says the cache fires "when every value moved under 0.05". That is true, but the
values it compares are the raw `sensors` values, before they are normalized (P3).

## Findings

### P1. BLOCKER. §6 and §7: the human bar is compared with a quantity that grows with P

**Defect.** "Merge" is the share of people whose modal cluster is shared with anyone. For a given pairwise
false-match rate f, it is about 1 − (1 − f)^(P−1). The human figures (Megreya & Burton 2006; Burton, White & McNeill
2010) are accuracies on single simultaneous same/different pair decisions: a hit rate and a false-alarm rate per pair.
Neither is a per-person rate over a population.

**How it misleads.** Reimpl at N = 6, tight ranges, threshold 0.97: the pairwise false-match rate is 0.013. At
P = 100 that gives a per-person merge of about 0.73, so row 1 fails even though the encoder matches pairs about ten
times better than the human false-alarm rate. At P = 5 the same bar is lenient. The verdict becomes a function of P.

**Fix (verified by the reimpl arithmetic).** Make the primary rates pairwise:
- **miss rate:** the share of same-person encounter pairs that land in different clusters;
- **false-match rate:** the share of different-person pairs that share a modal cluster.

Report both for twins and for others, at every P. Apply the checked human hit and false-alarm figures to these rates.
Keep the per-person split and merge as consequences, not as the bar. The human figures are simultaneous matching, not
recognition after a gap, so the bar is indicative, and it is derived from the papers' reported spread, not "10–20%".

### P2. BLOCKER. §5: the threshold grid ends below the operating point; §2's rationale is wrong

**Defect.** Reimpl, at tight ranges: the cosine between two different people averages 0.845 at N = 4, 0.846 at N = 6
and 0.854 at N = 10. In normalized units it is set by the variance of the normalized features, about
0.5/(0.5 + 2·Var v), and hardly by N. At loose ranges it is about 0.97 at every N. The cosine of a person with
themselves at σ_w = 0.4 has its 10th percentile at 0.974–0.981. The pairwise false-match rate at N = 6 is:

| threshold | 0.90 | 0.95 | 0.97 | 0.98 |
|---|---|---|---|---|
| false-match rate | 0.24 | 0.05 | 0.013 | 0.004 |

The miss rate at σ_w = 0.4 rises to 0.13 at 0.98. The trade-off lives between 0.95 and 0.99, and the grid's top
value is 0.95. §2 predicts from L11's single-sensor 1/N law. Here every feature differs at once, so N mostly narrows
the spread of the between-person cosine rather than diluting the distance, and the declared range dominates.

**How it misleads.** At 0.95, N = 6, every row of §7 would read "partial" from a cutoff of the grid, not from the
encoder. And the "N" axis would be read as dilution when it is mostly about which features are included (P11).

**Fix (reimpl verified; unverified on Maxim).**
- Run thresholds 0.70 to 0.99 in steps of 0.01, at least 0.90 to 0.99 at 0.01.
- Add a threshold-free geometric measure per cell: the distributions of within-person (frame-to-frame) and
  between-person cosine, with their AUC and d′. This is the "variance of cos between person pairs" the owner asked
  about, and it attributes the L-encoding layer without a tuned threshold.
- Rewrite §2's rationale before freezing, keeping the prediction class.

### P3. BLOCKER. §3 and §4: `min_delta` compares raw values, and the protocol never fixes their units

**Defect.** `SensorEncoder._max_delta(prev, sensors)` takes the absolute difference of the raw values, before
`_normalize_value`. The protocol does not say whether `sensors` carries metres and hertz with raw `ranges`, or values
already normalized to [0, 1].

**How it misleads.** In raw units, voice pitch in hertz moves more than 0.05 on every frame, so the gate never fires.
Height in metres, at σ_w = 0.1, moves about 7 mm, so on a body without pitch the gate fires on almost every frame.
Normalized at tight ranges, σ_w = 0.1 gives about 0.03 per feature per frame pair, and the gate fires on about half
of the frame pairs at N = 6 (estimate: 0.90^6). At loose ranges it also fires between different people. So
"the cache is the limit", or "the cache doesn't matter", would be a property of the unit choice.

Maxim's own bodies declare ranges in raw units (the `saturation` [0, 20] example in L11), so on a shipped body
`min_delta` is unit-dependent. That is itself a candidate pushback.

**Fix (verified by reading the source).**
- Pin the units in §4.
- Run both encodings: raw values with raw ranges, as a body declares them, and normalized values with [0, 1] ranges.
- Log, per cell, how often the gate fires on pairs from the same person and on pairs from different people.
- State that the gate compares against the last reading actually encoded (the stash is written only on a scan or D2).

### P4. BLOCKER. §3 and §7: "L-shipped" is not what ships

**Defect.** A body can't declare `modality: person`; `spec.py` refuses it. Today, a person's features reach the EC
only through the `world` channel: gained, frozen, at 0.85, and summed in one `encode_sensors` call with every other
world sensor (`runtime/substrate_proposal.py::_SUBSTRATE_CHANNELS`, with one cluster per modality per tick).
Encoding a person alone under `"person"` is a configuration Maxim would have to add.

**How it misleads.** Row 1 would read as "Maxim can do this today". The real path adds the environment's sensors to
the sum (past N = 15 by L11), so a change in light level could split a person's clusters. The one-person-per-call design also assumes a membrane
that encodes one foveated person at a time, which is #1810 Q1's open question.

**Fix (unverified).**
- Add an as-shipped arm: `modality="world"` with its defaults, the person's features plus k ∈ {0, 6, 16}
  environment sensors that vary independently of the person.
- Label every `"person"` arm "requires a Maxim change: a new tag and its policy".
- Name the one-person-per-call assumption in §9.

### P5. BLOCKER. §3 and §7: the three layers can't be told apart, and "best threshold" is tuned on the reported data

**Defects.**
- L-features ("nearest neighbour, best threshold") and L-encoding ("exact cosine match") don't say whether they
  cluster online in encounter order, with the same first-observation-wins or running-mean policy as the EC, or match
  offline. If L-encoding is online with no cache, it equals L-shipped at `min_delta` = 0 except for threshold choice.
- The best threshold is picked on the same seeds it is scored on. With about 3,456 L-shipped cells (more after P2),
  some cell passes by chance.

**How it misleads.** Row 3 ("L-encoding works but L-shipped doesn't") could fire only because L-encoding got an
oracle threshold and L-shipped got a grid. And a "region" could be one lucky cell.

**Fix (unverified).**
- **L-features:** online leader clustering in feature space with a Mahalanobis distance (σ_w known), under both
  centroid policies.
- **L-encoding:** the threshold-free cosine distributions (P2), plus the same online algorithm on embeddings with
  no cache.
- **L-shipped:** the real `encode_sensors` and EC.
- Choose the threshold on seeds 0–24 by one rule written now (for example, the maximum median PRIMARY), use the same
  rule for every layer, and report on seeds 25–49.
- A "region" needs at least two adjacent thresholds that pass on the held-out seeds.

### P6. SHOULD-FIX. §5: does a seed redraw the population, or only the order?

**Defect.** "50 seeded orderings" reads as one population per cell.

**How it misleads.** One draw with a natural near-twin pair sets a cell, and the band shows only order variance.

**Fix (unverified).** Redraw the population every seed. Add a sub-arm with a fixed population and shuffled orders to
show the order variance alone. Define the tight range from the distribution, not from each sample, so it doesn't
move with P.

### P7. SHOULD-FIX. §6: ties, None and degenerate values are undefined

**Defects.**
- A 3-frame encounter can split 1/1/1, and K = 5 encounters can split 2/2/1, so "modal" has ties.
- Under gain, a reading at normalized 0.5 everywhere returns `None` (D2); no rule covers it.
- The all-split degenerate case scores PRIMARY = 0.2 at K = 5, not 0.

**Fix (verified by arithmetic).**
- An encounter with no strict mode counts as split, and a frame that returns `None` counts as its own singleton.
- Publish the degenerate values (all-split and all-merge) per K and P, next to the results.

### P8. SHOULD-FIX. §6: the controls are underspecified

**Defects.**
- The floor must score "near chance", but chance is never defined, and it depends on the threshold.
- There is no positive control.
- No determinism check. Node ids are `uuid4`, so only partitions can be compared.

**Fix (unverified).**
- The floor is a permutation null: shuffle the person labels across encounters, keep the clusters, and rescore. The
  run is void if the real floor arm falls outside the null's 95% interval.
- Positive control: at σ_w = 0 and P = 5, L-features and L-encoding must score PRIMARY = 1 at some threshold.
- Determinism: rerun three cells; partitions must be identical. The run is void if any control fails.

### P9. SHOULD-FIX. §4: twins, clothing change and hue

**Defects.**
- Is a twin inside P or added to it? At P = 5, 20% is one person.
- "Within 0.5 SD on every feature" doesn't say whether the twin is drawn uniformly in a box or with the feature
  correlations respected.
- Neither the stress condition nor the twins appear among §5's factors.
- Hue is circular but `_normalize_value` is linear: hue 0.01 and 0.99 are one colour, encoded as far apart as possible.

**Fix (unverified).**
- Twins are inside P; at least one pair per population.
- Draw the twin from the correlated distribution, conditioned on the box.
- Make stress {off, on} a grid factor, applied at encounter 3, with recognition before and after.
- Replace hue with two non-circular colour coordinates (for example a\* and b\*), or state the wrap as a limit.

### P10. SHOULD-FIX. §4: the distributions are chosen after the freeze

**Defect.** Sources "written into the code" leave means, SDs and limits free after the freeze; ranges set the
outcome (P2).

**Fix.** Table the distributions, ranges and sources in the protocol before freezing.

### P11. SHOULD-FIX. §4 and §5: N is confounded with which features, and the names test is one cell

**Defects.**
- A fixed feature order makes each step of N change the kind of feature too. Uniform features (normalized variance
  1/12) separate people more than tight Gaussians (0.046), by P2's formula.
- SHA bases have cross-cosine about ±0.05 at 384 dimensions, so the name set biases every cell, not one.

**Fix (unverified).**
- A leave-one-out ablation at N = 10, and five random feature subsets at each N.
- Make the name set a factor (five sets) across the whole grid, and report the outcome class per set.

### P12. SHOULD-FIX. §4: scale and order

**Defects.**
- P tops out at 100, while a city NPC meets thousands.
- Clusters don't expire on any clock (#1810 §2.7), so "gap" here means intervening encounters only.
- The interleaving may schedule the same person twice in a row, which hands the second encounter to the gate.
- `agent_id` is unspecified. Shipped is one observer, one stash across people; a per-person stash hides the cache.

**Fix.**
- Extrapolate to large P from the pairwise rates (P1), and check that against one P = 500 cell.
- Say in §9 that time-based forgetting is untested.
- Forbid back-to-back encounters, or make them a factor.
- Fix `agent_id` as one observer.

### P13. SHOULD-FIX. §7: the decision rows conflict with Maxim or are ambiguous

**Defects.**
- Gain with a threshold other than 0.85 is arm A5 (stability 0.00; `SensorEncoderConfig`: "never combine"). A pass
  there is a pushback against a recorded decision, not a setting.
- `pattern_threshold` is a single field per `SensorEncoder`, with no per-modality threshold. "Its own threshold"
  therefore means a Maxim change or a second encoder per agent.
- "σ_w ≤ 0.2" (every level or any?) and "≤ the human reference" (which statistic?) are ambiguous, and the rows
  overlap (tight but not loose ranges; P = 5 but not P = 100).

**Fix.**
- Every σ_w ≤ 0.2 must pass at the 90th percentile over held-out seeds, per range setting and P; add rows for
  range-only and P-only passes; note A5 and the per-encoder threshold under "Next".

### P14. NIT. §6: L11 comparability

Split and merge are analogues of stability and discrimination; nothing matches separation, and the bake-off measured
single-sensor excursions, not populations. Only the min form is shared; the numbers aren't comparable. Say so.

### P15. NIT. §1: half of Q3

Q3 asks "the Receptor registry as a channel, or §B's own encoder". The probe tests the SensorEncoder route only. Say
that it answers that half, and that a threshold found here is evidence for Maxim's own pre-registration, not a
substitute for it.

### P16. NIT. §3, step 0

A fallback to `"world"` inherits gain and a frozen centroid by default. Set `gain_modalities` and
`frozen_centroid_modalities` explicitly in every arm, whatever the tag.

## Verdict

**Run after folds.** P1 to P5 must fold, or the run can come back misleading. P1 makes the verdict a function of P.
P2 puts the grid's top below the operating point. P3 leaves the cache's effect undefined. P4 tests a path that doesn't
ship. P5 leaves the layers unattributable and lets the threshold choice leak the answer. None of them needs a
redesign: they add arms and metrics, and pin definitions. P6 to P12 are cheap and close the "we should have done X"
gaps: ablation, name sets, larger P, controls, determinism.
