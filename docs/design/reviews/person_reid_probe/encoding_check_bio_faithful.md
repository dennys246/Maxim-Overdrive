# Pre-push review: Bio-faithful integration lens, the A-world encoding check

**Reviewed:** two new, uncommitted files, `spikes/person_reid_probe/encoding_check.py` and `read_encoding_check.py`, read in full. Context read: `stage1.py` (`_feature_sim`, `_encounter_scores`, `_rates`, `_select`, `_verdicts`, IMPLEMENTATION_NOTES), `stage2.py` (`Cell`, `cells`, `_environment`, `build_stream`, `ideal_labels`, `shipped_labels`, IMPLEMENTATION_NOTES), `population.py::frames`, `read_stage2.py` (`NOTES`, `row_of`, `flags_of`), protocol §3, §7 and §10, and the earlier bio-faithful report and its delta (`stage3_scripts_bio_faithful.md`, B1, where this check was proposed).

**Maxim reference:** the pinned tree at 0dd412e4 (`<maxim-venv>`'s source). Read: `src/maxim/similarity/encoder.py` (`_normalize_value`, `_sensor_embed`, `SensorEncoderConfig`, `SensorEncoder.encode_sensors`), `src/maxim/similarity/ec.py` (`pattern_complete_or_separate`, `ECConfig`), `src/maxim/runtime/substrate_proposal.py` (the channel comment at lines 430–447 and 733–756), `docs/limits/l11_sensor_dilution.md` (the N = 6/8 rows and the 2026-09-15 saturation row).

**What I ran.** `<scratchpad>/review_ec_bio/probe_rules.py`, in `<maxim-venv>` with `-E -s -W error` from `spikes/person_reid_probe/`. On seeds 25–34 of five A-world cells it builds each stream with `stage2.build_stream`, embeds it with the check's own `encoding_check._embeddings`, and scores it three ways: Stage 1's rule as the check uses it (a's first frame), Stage 1's best-of-3 diagnostic, and an oracle-gallery identification rule (each person's first-encounter first frame is the gallery; a return is assigned by 2-of-3 vote over each frame's best gallery match at or over the threshold, or by plain argmax for closed-set rank-1). It also measures each frame's gained weight mass, Σ(|v−0.5|·2)³, split into person and environment. The output is in `<scratchpad>/review_ec_bio/probe_rules.out`. I also read, without touching, the four cells the in-progress run has finished (`encoding_check/cells/stage2_3`, `_68`, `_69`, `_70`), and `stage2_read/reading.csv`'s A-world rows.

| cell (seeds 25–34) | Stage 1 rule, best max(fm, miss) | best-of-3 | oracle identification, best | closed-set rank-1 | gained mass per frame, person / env |
|---|---|---|---|---|---|
| centre:world (E = 6, drawn) | 0.411 at 0.715 | 0.418 | 0.481 | 0.519 | 1.77 / 1.48 |
| oat:e=20 | 0.762 at 0.85 | 0.762 | 0.756 | 0.244 | 1.71 / 4.73 |
| oat:e=0 | 0.048 at 0.93 | 0.031 | 0.019 | 0.981 | 1.67 / – |
| oat:place=shared | 0.040 at 0.94 | 0.032 | 0.062 | 0.938 | 1.76 / 1.17 |
| oat:place=fixed | 0.016 at 0.95 | 0.008 | 0.006 | 0.994 | 1.69 / 1.45 |

The four finished cells agree with the probe: centre:world's encoding layer, fine selection 0.74/0.745, fails the band (AUC 0.904); at 0.85, offline false-match is 0.170 and miss 0.625. Its `features` layer fails too (0.735/0.74).

---

## Answers to the five questions

**1. Is the attribution sound as a claim about Maxim?** As a claim about *this vector*, yes, for every A-world row 3 there is today. All 77 A-world row-3 cells in `stage2_read/reading.csv` have E ≥ 6 at a place drawn per encounter, and in that regime even an oracle-gallery nearest-prototype rule re-identifies only half the returns (0.52 rank-1 at the centre, 0.24 at E = 20). No threshold choice or exemplar rule rescues it. As a claim about *Maxim*, it holds for one route only: person features summed into the `world` channel. Maxim doesn't ship that route; it is the probe's construction of "today's only route" (§3). The words in `read_encoding_check.py`'s docstring overstate what is measured (S1). The claim also depends on how the probe builds its environment (S2), it bundles gain with the environment (S3), and it counts replicates as cases (S4).

**2. Does the check encode what Maxim's shipped route would encode?** Yes. `_embeddings` calls Maxim's own `_sensor_embed` with the stream's ranges, `dim` 384 and `gain_exponent` 3.0 when gained. That is exactly what `encode_sensors` computes for `modality="world"` under `SensorEncoderConfig`'s defaults (`gain_exponent=3.0`, `gain_modalities={"world"}`, `embedding_dim=384`), and `stage2.shipped_labels` sets the same values explicitly. Ranges: person sensors carry their declared tight or loose physical ranges in physical units, or (0, 1) on pre-normalized values; `_normalize_value` makes those identical, so `units` doesn't change the vector. Environment sensors are `env_0..` on (0, 1). The key names are the probe's own, and the name-set levels move only the person keys. A gained all-rest frame embeds to zero, which Maxim's D2 branch returns as `None`; the check counts those (`none_frames`). The environment's *form* (four places, each sensor uniform per place, all redrawn per encounter) is the probe's, not Maxim's (S2). The seed-0 abort compares the check's leader clustering with `ideal_labels`, which is a self-consistency check on the same function, not a check against Maxim's EC. That is enough here because Stage 2 already measured ideal equal to shipped at A-world's frozen, ungated settings.

**3. Does Stage 1's rule make "encoding fails offline" mean what the attribution says?** Only partly. The exemplar is right: a's first frame is the prototype a frozen-centroid EC would keep if nothing captured it first. The 2-of-3 median matches §6's vote. But Stage 1's rule is *pairwise verification*, which counts a false match whenever *any* other person's score reaches the threshold. Maxim's EC decides by *identification*: `pattern_complete_or_separate` takes the best node at or over the threshold. Identification is the easier test. At E = 0 the probe finds identification error 0.019 against verification's 0.048. So a vector can pass the EC's own decision rule while failing Stage 1's, and "fails offline" is a sufficient sign of inseparability only where identification fails too. It does in every A-world row 3 measured (see the table), so no current attribution is wrong, but the rule doesn't guarantee that (S1). Best-of-3 doesn't change the verdict (0.418 against 0.411). A mean-of-frames exemplar, the running centroid's rule, wasn't measured. It doesn't matter for row 3, which reads L-online-ideal, a frozen first prototype.

**4. Could the claim go to Maxim (#1810)?** Yes, as evidence for Q3 (which route a person takes), labelled as S2 to S4 require. The labels: it is the probe's route, not one Maxim ships; the environment is synthetic, and in `drawn` every environment sensor jumps between encounters; it is gained at Maxim's default exponent; E = 0 and the features layer are cited beside it as the controls that separate gain from environment; the counts are per independent condition; and the pin is 0dd412e4. Unlabelled, "77 of 77 A-world row 3s are the encoding" reads as "the world channel can't carry identity". The evidence supports something narrower: summing a person into a channel whose other sensors all change between encounters destroys re-identification, and the damage grows with E.

**5. Does anything contradict a Maxim decision?** No. The evidence *supports* one: `substrate_proposal.py`'s channel rule (one `encode_sensors` per channel, "NEVER merged", citing `docs/plans/archive/exteroception_interoception_seam.md`, because the pre-seam merge diluted exteroceptive direction). The pushback is to extend that seam to a person channel, as the first review's B1 said. Two things are not contradictions and shouldn't be cited as such. E = 0 (six person features, gained) passing offline doesn't contradict L11's N = 6 row, which measures the stability of drive-state clusters under noise, a different quantity. Gain also doesn't fail here because the environment "rests": the probe's environment never rests by construction, which is the case L11's 2026-09-15 row names ("a declared rest the world never rests at is a constant, not a neutral").

---

## Findings

### S1. SHOULD-FIX: `read_encoding_check.py` (module docstring, `attribute`): "encoding" is defined as "the online layers had nothing separable to find", but what is measured is "Stage 1's pairwise verification fails on its fine selection"

**Mechanism.** `attribute` sets `"encoding"` from `enc["verdicts_fine"]["meets_band"]`, which comes from `stage1._rates`. That is per-pair verification: a pair of people falsely matches when any encounter of one scores at or over t against any of the other's, whoever else scores higher. Maxim's EC, and L-online-ideal, assign a frame to the *best* prototype at or over t. Verification is stricter, so a vector separable by the EC's own rule can fail Stage 1's. Measured: at E = 0, oracle identification error is 0.019 against verification's 0.048, and at `place=shared` the gap runs the other way (0.062 against 0.040), so neither rule bounds the other in general.

**Failure scenario.** A future A-world row 3 nearer the border (an E = 6 cell at `place=shared` with σ_w 0.4, say, or a Stage 3 level) fails verification offline, where an oracle-gallery identification would pass. It is labelled "encoding: nothing separable to find", and #1810 is told the vector carries no identity when Maxim's own decision rule could find it. Today's 77 cells are not at risk: the centre's closed-set rank-1 is 0.52.

**Fix (verified as a measurement, not as code).** Either reword "encoding" to what is measured ("fails Stage 1's offline verification on its fine selection"), or write an identification column beside it (oracle-gallery rank-1, or identification error at the selected pair). The probe above computes it on seeds 25–34 in under a minute per cell, from the same `_embeddings` and `person_major`.

### S2. SHOULD-FIX: `read_encoding_check.py::main` and `encoding_check.py::NOTES` don't carry the conditions the attribution depends on

**Mechanism.** `attribution.json`'s notes are the check's `NOTES` plus the reader's own. Neither says what `read_stage2.py::NOTES` says about A-world: the environment is this probe's (4 places, each sensor uniform on its range per place, jitter 0.02), `drawn` redraws *every* environment sensor between encounters, `fixed` ties the place to identity, and `shared` is the vendor's best case. Nor do they say the route itself (person features inside `world`) is hypothetical. The file `place` column is written, but its meaning isn't.

**Why it matters here.** The attribution is mostly a measurement of the place rule. Holding E = 6 and gain fixed, the place rule alone moves the centre's error from 0.41 (`drawn`) to 0.04 (`shared`) and 0.016 (`fixed`). #1810's scenario (`person_reid_DRAFT.md` §1: the fire beside the stall goes out between encounters) changes one environment sensor, not all six. So `drawn` is near the worst case and `shared` the best, with #1810 in between.

**Failure scenario.** `attribution.json` goes upstream reading "world: row 3 encoding: N". A Maxim reader takes it to mean that the world channel can't carry a person in the fire scenario, when every attributed cell redrew all E environment values between encounters.

**Fix (unverified).** Copy `read_stage2.NOTES`' A-world environment and place notes into `attribution.json` (as the delta review's S-B did for `read_stage3.py`). Also state that "drawn" redraws all E sensors per encounter, which is not #1810's single-change scenario.

### S3. SHOULD-FIX: `encoding_check.py::NOTES` and `read_encoding_check.py::attribute`: "encoding" bundles gain with the environment, and the attribution row doesn't cite the two controls that separate them

**Mechanism.** NOTES reads the failure as "the environment summed into the embedding, and gain". The check's own data can separate the two, but only from other cells: `oat:e=0` (gain without environment) passes offline (0.048), and the `features` layer (environment without gain or embedding) fails at the centre (0.735/0.74 selected, not meeting). Gain is not neutral, though. It sets the environment's share of the vector, and the share grows with E: the gained mass per frame is person 1.77 against environment 1.48 at E = 6, and 1.71 against 4.73 at E = 20. `attribute` writes `features_meets_band` but labels it only "secondary", and the e = 0 cell is never named.

**Failure scenario.** "Maxim's gain on the world channel destroys identity" or "the environment does, gain is irrelevant": either goes upstream from the "encoding" counts. The first is contradicted by e = 0. The second overstates, because no layer measures the *ungained* `_sensor_embed` of person plus environment, which is the vector an ungained world route would encode.

**Fix (unverified).** In `attribution.json`'s notes, name `oat:e=0` and the features layer as the controls the reading rests on. Say that the ungained embedding of the same call was not measured, and that the environment's share of the gained vector is a property of the uniform-per-place construction.

### S4. SHOULD-FIX: `read_encoding_check.py::main` counts replicate cells as independent cases

**Mechanism.** The vector `build_stream` makes depends on `n`, `ranges`, `sigma_w`, `p`, `stress`, `twins`, `names`, `e`, `place` and gain. It doesn't depend on `centroid` or `min_delta`, and `units` leaves the embedding unchanged (`_normalize_value` on pre-normalized values over (0, 1) is the identity). So A-world's 64 cross cells are 8 conditions (ranges × σ_w × P), each run 8 times under different seeds. The `shipped` E = 6 cell is the centre's condition, and `shipped` E = 20 is `oat:e=20`'s. The finished cells show it: 3 and 68 differ only in `centroid`, and their offline AUC is 0.904 and 0.869, which is seed spread on one condition, not two results. `counts` in `attribution.json` then prints "stage2: row 3 encoding: 77", or thereabouts, from roughly 19 independent A-world conditions.

**Failure scenario.** #1810 is told that 77 conditions failed in the encoding, nearly four times the evidence there is.

**Fix (unverified).** Report the counts per distinct vector condition too, with replicates' spread, or state in the notes that centroid, `min_delta` and units don't enter the check's vector. It also means the check spends about 8× its needed compute on the cross. That is the owner's cost call, not a defect.

### N1. NIT: `read_encoding_check.py::attribute` doesn't write the offline reading at 0.85

The fine selection under gain lands away from 0.85, at 0.74/0.745 for the centre. An "online" attribution there would rest on a threshold that `SensorEncoderConfig`'s comment says gained modalities run at unchanged ("never combine"; L11's A5 is the raised direction). The cell files already hold the curves: centre:world at 0.85 has offline false-match 0.170 and miss 0.625. A column for the fixed-0.85 verdict would let the #1810 claim state the shipped threshold's reading directly.

### N2. NIT: `read_encoding_check.py` (docstring): "online" is about L-online-ideal, not Maxim's EC

Row 3 reads L-online-ideal, a frozen first prototype with no gate. An "online" attribution therefore says something about Maxim's EC only where the two were measured equal: frozen, with the gate silent (A-world's physical-unit cells, `stage3_scripts_bio_faithful.md` "Checked and sound"). In running-centroid or normalized, gated A-world cells it says nothing about Maxim's centroid or gate. One sentence in the notes would stop the `centroid` column being read as the cause. "Online" also includes transitive cluster merge, which offline's direct match doesn't have (`stage2` IMPLEMENTATION_NOTES), so it can't separate order effects from transitivity. Worth saying in the same sentence.

---

## Checked and sound

- **The vectors are the online layers' own.** Same seeds (`cell.seed_for`), same stream (`stage2.build_stream`), the same `_sensor_embed` call as `ideal_labels`, including gain and ranges. `person_major` refuses a stream that isn't every (person, encounter) once with its frames together, so the reorder can't silently mispair frames.
- **Stage 1's rule is applied unchanged** (`_encounter_scores` with `exemplar="first"`, `_rates`, `_select`, `_verdicts`), with selection on seeds 0–24 and the verdict on 25–49, like with like with row 3's fine selection (§10, owner 2026-11-26). Merge over the whole population instead of P = 20 subsets is labelled, and the attribution doesn't use it.
- **The exemplar is the right one for row 3:** a's first frame of its first encounter, in stream order, is the frozen prototype L-online-ideal founds when nothing captures the frame first. The gap between the two is what "online" is meant to name.
- **Gain is applied where the arm is gained** (`cell.gain`, so A-world is gained unless `gain_on` says otherwise), at the exponent Maxim defaults to. D2's zero vectors are counted rather than dropped.
- **The check changes no §7 row.** It is a labelled diagnostic, as the first review's B1 fix asked and §10 rules. It replaces `world_row3_unattributed` beside the reading, not inside it.
- **The direction of the result is robust to the rule.** Exemplar choice (first or best-of-3) and decision rule (verification or oracle identification) all fail at the centre and at E = 20, and all pass at E = 0, `shared` and `fixed`.
