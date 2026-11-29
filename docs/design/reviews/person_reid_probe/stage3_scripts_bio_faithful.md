# Pre-push review: Bio-faithful integration lens, person re-ID probe Stage 2 readers and the Stage 3 plan

**Reviewed:** `git diff 9f8f381..HEAD -- spikes/person_reid_probe/`, which adds `read_stage2.py`, `stage3.py` and `read_stage3.py`. For context I also read `stage2.py`, `population.py`, `protocol.md` (all of it, §10 included), `results.md` and `stage3/triggers.json`.

**Maxim reference:** the pinned tree at `.worktrees/_tools/maxim-0dd412e4/`, commit `0dd412e4046d9e28b7b4acee608faf256589743e`. Files read:
- `src/maxim/similarity/encoder.py`: `_sensor_embed`, `_normalize_value`, `SensorEncoderConfig`, `SensorEncoder.encode_sensors`, `_max_delta`, `last_encode_margin`
- `src/maxim/similarity/ec.py`: `ECConfig.frozen_centroid_modalities`, `pattern_complete_or_separate`, `_complete_or_separate_locked`, `_ModalityMatrix.scan`
- `src/maxim/runtime/substrate_proposal.py`: `_SUBSTRATE_CHANNELS` and the two per-channel encode loops
- `docs/limits/l11_sensor_dilution.md` (the bake-off table, A1 and A5)
- `docs/plans/bio_faithful_roadmap.md` (the EC row)

**What I ran** (outputs only under `<scratchpad>/review_s3_bio/`):
1. `python3 -I spikes/person_reid_probe/read_stage2.py docs/.../stage2 docs/.../stage1_a1a2/stage1_selected.csv <scratch>/r2`. It exits 0, both controls pass, and its 12 triggered levels match `stage3/triggers.json` (plus A-world's P = 500, which the owner's ruling drops).
2. `<scratch>/code/offline_world.py`, run in Maxim's venv (`-E -s -W error`). It builds the probe's own streams with `stage2.build_stream` on seeds 25–29, embeds them with Maxim's `_sensor_embed` (gain 3 where the arm is gained) and measures offline frame-pair cosines. It compares within-person pairs from different encounters with between-person pairs, twins excluded.
3. `<scratch>/code/one_place.py`, run in Maxim's venv. It is A-world's centre with every encounter at one shared place, pushed through Maxim's real `SensorEncoder` and `EntorhinalCortex` on seeds 25–36. Its seeds differ from the reported cells, so its numbers are indicative only.

One small process at a time, no network.

---

## Findings

### B1. BLOCKER: `read_stage2.py::row_of` reads A-world's environment failure as row 3 ("online leader clustering is the limit"). The cause is the encoding.

**Mechanism.** Rows 1 and 2 come from Stage 1, which has neither environment nor gain. `NOTES[0]` says so: "A-world's rows 1 and 2 are those of its person features". So in every A-world condition the encoding check runs on a different vector from the one A-world actually encodes: here it is the person features, gained, plus E environment sensors, at a place drawn per encounter. Whatever breaks re-ID in that vector cannot read as row 2, so it falls through to row 3.

**Measured.** At A-world's frozen, physical, ungated settings, L-online-ideal and L-shipped give byte-identical rates at every threshold (`003_centre-world.csv`). Maxim's EC there is exactly our leader clustering, so the online decision adds nothing to explain. The offline geometry already fails:

| A-world, Maxim's `_sensor_embed`, gain 3 | within-person cos p10 / median | between-person median / p90 | AUC | within-person pairs below 0.70 |
|---|---|---|---|---|
| E = 6, place drawn (the centre) | 0.503 / 0.784 | 0.317 / 0.720 | 0.890 | 0.338 |
| E = 0 | 0.962 / 0.993 | 0.223 / 0.823 | 0.993 | 0.000 |

At E = 6, a third of a person's frame pairs across encounters fall below 0.70 before any clustering happens. The return encounter sits at another place, and the gained environment term rotates the vector away. The centre's ideal fine selection reaches 0.60/0.605 and still misses 0.50.

**Failure scenario.** Under row 3, all 64 A-world cross cells, the A-world centre and the as-shipped E = 6 and E = 20 cells all read "online leader clustering is the limit (order, prototypes)", and §7's next step is "a finding on the EC's online decision". Cited to #1810, that names the wrong mechanism. Maxim's EC does exactly what an ideal online clusterer does here. The defect is that person features and the environment are summed into one vector.

That is the dilution Maxim already recorded and fixed for audio: `substrate_proposal.py` says one encode per channel, "NEVER merged", citing `docs/plans/archive/exteroception_interoception_seam.md`. The real pushback is to extend that seam to a person channel, citing the seam plan. A row-3 claim about the EC's online decision would invite Maxim to look in the wrong place.

**Fix (unverified).** Leave the frozen rows alone. Add a labelled diagnostic beside them, as `row7_example` does: an offline L-encoding of A-world's actual vector (gain plus environment, `_sensor_embed`, the same §5 selection), flagged per cell, for example `world_encoding_fails_offline`. The results then state the A-world reading with it. The cost is about one Stage 1-sized pass over the A-world cells. The streams and embeddings already exist in `stage2.build_stream` and `ideal_labels`.

### S1. SHOULD-FIX: the `place=fixed` level makes the environment an identity code, so it isn't the #1810 vendor case it names

**Where.** `stage2.py::_environment` (`fixed = rng.integers(PLACES, size=cell.p)`, one place per person), carried by `read_stage2.py` (`oat:place=fixed`, which triggers) and `stage3.py::plan` (32 cells crossed for the level).

**Problem.** With 4 places and 20 people, each person is always met at their own place. The environment therefore labels which of 4 groups the person belongs to. Offline AUC goes up to 0.999, higher than E = 0's 0.993 (my run: within-person p10 0.965, between-person p90 0.685). The vendor case in `reviews/person_reid_probe/delta2.md` N3 is "same place every time": the observer stays put, and the environment is the same for every person.

**Measured, through Maxim's EC.** Seeds differ, so this is indicative:

| A-world at E = 6, threshold 0.85 | false-match | miss | non-twin merge, P = 20 |
|---|---|---|---|
| one shared place (the vendor) | 0.082 | 0.056 | 0.75 |
| a place per person (the probe) | 0.027 | 0.050 | 0.375 |

The pairwise reading (row 6) survives, but the probe's level halves the merge rate and triples the false-match margin. Both come from an identity leak in our construction, not from Maxim.

**Failure scenario.** Someone cites "the vendor case works as shipped at 0.85" with the probe's numbers. Stage 3 then spends 32 cells crossing an artefact, and any verdict that flips under it (the game bar at P = 20, say) is ours.

**Fix (unverified).** Name it in `NOTES` and in the results as "a place per person (environment correlated with identity)", not "the vendor case". Report it beside a one-shared-place level if the owner wants the real vendor case run.

### S2. SHOULD-FIX: nothing the readers write says that A-world's numbers depend on how this probe builds its environment

**Where.** `read_stage2.py::NOTES` and `paired` (the `arm` factor), and `read_stage3.py`.

**Problem.** Each environment sensor is uniform on its range per place (§3 chose this on purpose, "so gain sees values anywhere"). Under gain 3, a uniform reading's mean weight is E[(|v−0.5|·2)³] = 1/4. A normally distributed person feature on its 1st–99th percentile range weighs about E|z|³/2.33³ ≈ 0.13. So each environment sensor carries about twice the mass of a typical person feature. A real world body whose sensors mostly rest near neutral would be silenced by the same gain.

`comparisons.json`'s `paired.arm` (median shipped score delta +0.59, readings `5->3` ×28) also bundles three changes into one "arm" effect: gain, E = 6 and the drawn place.

**Failure scenario.** Someone reads "A-world's environment breaks re-ID" with these magnitudes as a statement about Maxim's world channel in general. The direction is supported (E = 0 reads row 6, E = 6 and E = 20 read row 3). The size depends on our environment distribution.

**Fix (unverified).** Add a note saying the A-world magnitudes are conditional on the environment construction (uniform values, 4 places, a place redrawn per encounter, jitter 0.02), and that `arm` bundles gain, environment and place. Name it in the results as a divergence in Maxim's vocabulary, ANALOG or OPEN: synthetic world sensors, not a declared body.

### S3. SHOULD-FIX: the summary and `comparisons.json` count row-7 examples as plain row 3, and row 3 can't separate the frozen-prototype reference from the running centroid

**Where.** `read_stage2.py::_summary`, `paired` and `NOTES[1]`.

**Problem.** L-online-ideal is a frozen first prototype. In running-centroid cells it is a different algorithm from L-shipped, not an upper bound on it. All 8 `row7_example` cells (6, 10, 14, 18, 22, 26, 30 and 34: running centroid, σ_w 0.4, P = 20) are cases where Maxim's EC meets the band and the frozen-prototype reference doesn't. The literal reading is kept, as the owner ruled.

Yet `_summary` prints "person cross readings {'3': 31, …}", and `paired.centroid` reports `6->3: 1, 3->3: 47` with no flag. A reader of `comparisons.json` sees 31 row-3 cells. In 8 of them Maxim's shipped layer passes, and in the running cells row 3 can't say whether the limit is online clustering or the centroid policy.

**Failure scenario.** "31 of 64 A-person cells: online leader clustering is the limit" goes to #1810. A quarter of those cells show Maxim's running centroid doing better than our reference.

**Fix (unverified).** Print and write row 3 split as `3` and `3 (row7_example)`. In `NOTES`, say that the row 3/4 split in running-centroid cells compares a frozen-prototype reference with a running-centroid EC. Also cite Maxim's stance here: `ECConfig.frozen_centroid_modalities` freezes every sensor modality and calls a running centroid for one "an unmeasured drift configuration", yet a new `"person"` tag on the default config would get a running centroid. Row 5's ask should name the centroid policy as well as the threshold.

### S4. SHOULD-FIX: the centre's row 5 against row 6 is a knife-edge set by Maxim's hashed bases, and the reading presents it as a mechanism result

**Evidence** (`read_stage2` output and the cell files). Shipped false-match at 0.85, against the band at 0.20:

| Cell | false-match at 0.85 (median) | reading |
|---|---|---|
| centre | 0.234 (p10–p90 0.15–0.39) | row 5 |
| name set b | 0.218 | row 5 |
| name set c | 0.186 | row 6 |
| name set d | 0.186 | row 6 |
| name set e | 0.245 | row 5 |
| P = 5 | 0.20 (2 of 10 pairs) | row 6 |

The game bar is not marginal: non-twin merge at 0.85 is 0.94–1.0 in all of them. The gained row-6 cells also fail the game bar at 0.85: 0.50 for `a5:person-gained`, and fails for the A-world E = 0, `place=fixed` and as-shipped E = 0 cells.

**Failure scenario.** "At Maxim's 0.85 a person encoder fails the human band, and a held-out threshold passes" is cited from the centre's row 5. The pairwise half of that claim flips with the sensor-name salt and sits inside the centre's own seed spread. The robust statement is the game bar: at 0.85, nearly everyone shares a cluster.

**Fix (unverified).** Have `reading_row` write the at-0.85 margin: worst median minus 0.20, and whether the 0.20 bar sits inside that threshold's p10–p90. In the results, cite row 5 and 6 together with the game-bar columns the reader already writes. A row-6 reading should never be quoted without its game-bar verdict (§7, "the results say which each cell meets").

### S5. SHOULD-FIX: `read_stage2.py::reading_row` labels `maxim_a5` against a threshold direction L11's A5 never measured

**Maxim's A5** is gain plus the scaled threshold 1 − 0.30/N, a raised threshold (`l11_sensor_dilution.md`, lines 45 and 125–142: "tightening the threshold on top makes noise separate too").

**What the flag does.** It marks every gained cell read at rows 3, 4 or 5, whichever way the pair moved. Every A-world pair the flag marks is at or below 0.85: 0.70/0.75 in most cells, 0.75/0.80 or 0.80/0.85 in the rest. One of those pairs, 0.80/0.85, even contains 0.85. Meanwhile the row-6 gained cells are read at 0.85/0.90 or 0.80/0.85, half off 0.85, and are not flagged.

**Failure scenario.** Through the protocol's label, `NOTES[3]` ("contradicts Maxim's recorded finding") gets attached to A-world cells at a lowered threshold. That claims a contradiction with an L11 result that never measured a lowered threshold under gain.

**Fix (unverified).** Split the flag by direction (`maxim_a5_raised` / `gain_lowered_threshold`). Keep A5's wording for the raised direction only, and state the at-0.85 pair's off-0.85 member for gained row-6 cells.

### N1. NIT: `read_stage2.py::_bound` flags a bottom bound the data in the file already resolves

All 74 bottom-bound cells are A-world plus its centre. L-online-ideal runs the fine grid down to 0.50, and in those frozen cells the ideal equals shipped. The centre's fine pair, 0.60/0.605, still fails (false-match 0.41, miss 0.50). The flag reads "a threshold past it might do better", but the file shows it doesn't. Say so, so nobody reads the bottom bound as an untested pass.

### N2. NIT: A-world's Stage 3 triggers were measured at a threshold nobody would set

The A-world centre's "held-out pair" is 0.70/0.75 only because every threshold fails. The world n = 10 trigger is false-match 0.1436 against a p10 of 0.1447, at 0.75. Following the rule as written is correct, but `triggers.json` and `levels.json` should say that A-world's levels were triggered at a bounded, failing pair. Stage 3's world results then can't be read as "the interaction at the working threshold".

### N3. NIT: `stage3.py::CROSS` runs A-world with a running centroid without labelling it as Maxim's unmeasured configuration

This is allowed: `ECConfig.frozen_centroid_modalities` is a public config field. But Maxim's comment says unfreezing world "requires the sequential-vs-isolated drift measurement first". These cells are that measurement, possibly useful upstream, and should carry the label so they aren't read as how the world channel ships.

---

## Checked and sound

- **L-shipped is Maxim's real path, configured explicitly.** `stage2.py::shipped_labels` builds `ECConfig(frozen_centroid_modalities=…, persistence_path=None)` and `SensorEncoderConfig(pattern_threshold=t, min_delta=…, gain_modalities=…, gain_exponent=3.0)`. Each matches a Maxim field, and every mechanism is set rather than inherited (§3). It calls `encode_sensors(agent_id, sensors, modality, ranges)` exactly as `substrate_proposal.py` does: one call per channel per tick, with the declared ranges.
- **A-world as one merged world call is today's route.** `_SUBSTRATE_CHANNELS` has exactly one world channel, with all its sensors in one encode, and `gain_modalities` defaults to {world}. Maxim ships world frozen (`frozen_centroid_modalities` = {interoception, audio, world}), so A6's centre (frozen, physical, `min_delta` 0.05, gained) is the as-shipped configuration.
- **Our ideal clustering and Maxim's EC agree where they should.** In frozen cells with the gate silent, L-online-ideal and L-shipped give identical rates at every shared threshold (A-world centre, E = 0, `place=fixed`). Maxim's scan uses `>=` and takes the first node on a tie, as our ideal does.
- **The gate rate is read from Maxim, not inferred.** It uses `last_encode_margin` returning None after a gated call (#786, `encoder.py`). In physical units it is about 0, since the raw pitch delta in Hz always exceeds 0.05; normalized, it is 0.21–0.39. That is evidence for §3's point that the gate ignores declared ranges (`_max_delta` compares raw values). Related, and to cite when this goes upstream: `encoder.py` already records a stated deferral of the "range values / units" provenance bullet to the fabric plan's Stage 4.
- **Stage 3 varies only what Maxim exposes, at values it allows:** `frozen_centroid_modalities`, `min_delta` ∈ {0, 0.05}, units (the caller's choice of values and ranges), and thresholds within [0.70, 0.999]. Gain and modality are not crossed. The extras, σ_w and ranges, belong to our population, not to Maxim.
- **`read_stage3.py`** applies `read_stage2`'s rules unchanged. It refuses a void Stage 2, refuses a file whose settings differ from the plan, and pairs each cell with the Stage 2 cross cell that differs only in the triggered factor, which is the interaction §5's Stage 3 exists for.
- **Row 1 attribution is correct:** stress reads row 1 in both arms (Stage 1: features miss 0.41–0.85 under clothing redraw), which is our features, not Maxim. Row 2 never holds in the main cross, consistent with Stage 1.
- **Divergences already stated in the protocol:** no NAc threshold widening (#1810 Q4, out of scope), no ATL (it doesn't affect matching, per `encoder.py`), `"person"` isn't declarable (`spec.py` `DECLARABLE_MODALITY_TAGS`), and one appearance channel. None of them is named as EARN, ANALOG or OPEN in the readers' outputs. Doing so in the results, with S2's environment construction, would close the lens's naming question.

**Author's checks (not the reviewer's text):**
- "Byte-identical rates at every threshold" is slightly overstated. In `003_centre-world.csv` the two layers agree on every median at 13 of the 14 shipped thresholds; at 0.96 the miss median is 0.775 (ideal) against 0.7625 (shipped). They are identical at the selected pair (0.70/0.75) and at 0.85.
- S1: `stage2.py::_environment` assigns one place per person, which is what protocol §5 wrote ("a fixed place per person (the #1810 vendor case)"). The code follows the protocol; the finding is against the protocol's choice.
