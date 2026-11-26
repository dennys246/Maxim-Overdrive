# Person re-identification probe: protocol (frozen before the run)

**For:** OD-C16, the SensorEncoder half of Maxim #1810's Q3 ("which route, and with what measurements?"). §B's own
encoder isn't tested. **Maxim:** `origin/main` `0dd412e4`, run from a local clone at that revision with its own
venv, read-only. **Status:** protocol, folded from its review (`docs/design/reviews/person_reid_probe/`). It is
frozen before the run starts and not changed after; anything learned later goes in the results, never here.

## 1. The question, and what it is not

**Question.** If an NPC is handed a person's perceivable features perfectly, can Maxim's EC, through its real sensor
encoder, tell people apart and recognize one again after a gap? And for which settings?

**Not tested:** perception (smoke, distance, occlusion, attention), which needs Overdrive's sensor after 5b; value
widening matching (#1810 Q4); sharing; forgetting; §B's own encoder. A good result here is necessary, not sufficient.

## 2. What is known before the run

From Maxim's `docs/limits/l11_sensor_dilution.md` and `similarity/encoder.py`: each named reading mixes two SHA-derived
bases, summed into 384 dimensions; cos ≈ 1 − 0.57/N for one sensor's full swing; `pattern_threshold` 0.85 per
encoder; the gain (A4) is on for `world` only, and Maxim's config says never to combine it with a moved threshold (A5).

**Preview, disclosed.** The protocol review reimplemented `_sensor_embed` in numpy (`reviews/person_reid_probe/
reimpl.md`, rerun by the author; an assumed between-person SD of 1/4.65 of the range for tight, 0.08 for loose). At
N = 6 and tight ranges, pairs of different people have mean cos 0.846 (10th–90th percentile 0.74–0.94). The 10th
percentile of a frame against the same person's noiseless reading is 0.979 at σ_w = 0.4. At loose ranges, the
between-person 10th percentile is 0.948–0.962. Pairwise false-match at tight ranges and 0.95 is 0.113 (N = 4), 0.050
(N = 6) and 0.031 (N = 10). An ideal online leader clustering (frozen first prototype, no cache) matched the offline
false-match within 0.002 at N = 6, P = 20 and 100 (delta review). This is the reimplementation's geometry, not
Maxim's behaviour, and it is why §5's grid reaches 0.99. **Prediction, given the preview:** at 0.85, about half of
all pairs falsely match at tight ranges, and nearly all at loose. Above 0.95 at tight ranges, the pairwise errors at
N ≥ 6 fall at or below the human band. The running centroid and the cache then cost some of that, by an amount not
previewed.

## 3. System under test

- **Step 0, feasibility, before anything else:** drive `SensorEncoder.encode_sensors(agent_id=…, sensors=…,
  modality=…, ranges=…)` against a fresh `EntorhinalCortex` per run. Confirm `"person"` is accepted there (a body
  can't declare it: `embodiment/spec.py` checks `DECLARABLE_MODALITY_TAGS`, which is {audio, world}). Confirm
  nothing in the path is nondeterministic or reaches the network. If the path can't be driven without a runtime,
  stop and report.
- **Every arm sets gain, centroid policy and threshold explicitly**, never inheriting a modality's default.
- **Arms:**
  - **A-person** (needs a Maxim change to ship): its own `SensorEncoder` with a `"person"` modality, so its threshold
    is its own, since `pattern_threshold` is per encoder.
  - **A-world, as shipped:** person features added to the `world` channel, gained, with a frozen centroid. They're
    summed in one call per tick with E environment sensors, E ∈ {0, 6, 20}. One person is in view per tick, an
    assumption stated as such. There are 4 places, and each encounter is at a place drawn per encounter. Each
    environment sensor's value per place is drawn uniformly on its range (so gain sees values anywhere from rest to
    extreme), with per-frame jitter of 0.02 of its range (under `min_delta` on normalized inputs only). **The as-shipped cell** is A-world with
    gain on, a frozen centroid, the threshold at 0.85 and `min_delta` 0.05, reported at E = 0, 6 and 20 (E = 0
    isolates gain and the frozen centroid from dilution; no E is sourced): today's only route for a person.
- **Layers, each a stated algorithm:**
  - **L-features:** pairwise verification in normalized feature space by Euclidean distance under a threshold.
  - **L-encoding:** pairwise verification by cosine on Maxim's own `_sensor_embed`, offline.
  - **L-online-ideal:** online leader clustering on `_sensor_embed`, with a frozen first prototype and no cache, the
    reference L-shipped is compared with.
  - **L-shipped:** online `encode_sensors`, as configured.

  For every layer, the threshold pair is chosen on seeds 0–24: the adjacent pair in §5's grid that minimizes
  max(median false-match, median miss), the lower pair on a tie. It is reported on seeds 25–49. Row 6 of §7 uses
  the fixed pair 0.85 with 0.80 or 0.90, whichever is better, with no selection beyond that. L-online-ideal is our
  own implementation on Maxim's `_sensor_embed`, not Maxim's EC.
- **The cache.** `_max_delta` compares raw values before normalization. So L-shipped runs with inputs in physical
  units, with inputs pre-normalized to [0, 1], and at `min_delta` = 0. The gate's firing rate is logged per cell. A
  finding that the gate ignores declared ranges goes to #1810 as its own point.

## 4. Population, noise and encounters

**Features**, in this order; N takes the first N: height, shoulder width, voice pitch (F0), clothing hue (as two
sensors, cos and sin, since hue is circular), clothing lightness, gait speed, hair lightness, build (BMI), stride
length, head width. N ∈ {4, 6, 10}, plus ablations at N = 6 dropping each feature in turn.

**Between-person distributions** (sex drawn 50/50). Status, checked 2026-11-25: voice F0 is checked against
secondary sources (about 120 Hz for men, 190 Hz for women), and the women's mean below is set from them. The other
rows are not checked against primary sources, and are labelled assumptions in the results. Under tight ranges the
declared range is the population's own percentiles, so after normalization the absolute SDs mostly cancel. What
matters is each distribution's shape (the sex bimodality) and the correlations. A loose-range cell does depend on
the SDs, and its results say so.

| Feature | Distribution | Source to check |
|---|---|---|
| height | M 1.75 ± 0.07 m, F 1.62 ± 0.065 m | NCD-RisC 2016 |
| shoulder (biacromial) | M 0.40 ± 0.02 m, F 0.36 ± 0.02 m; r = 0.5 with height | anthropometric survey (ANSUR II) |
| voice F0 | M 120 ± 20 Hz, F 195 ± 25 Hz | secondary sources (Titze 1989's framework) |
| gait speed | 1.3 ± 0.15 m/s | Bohannon 1997 |
| BMI | 25 ± 4 | survey data, as for height |
| stride | 0.75 ± 0.07 m; r = 0.7 with height | gait literature |
| head width | 0.15 ± 0.006 m | ANSUR II |
| hue, clothing and hair lightness | uniform on their range | assumption |

**Declared ranges:** tight is the 1st to 99th percentile of the generating distribution (computed analytically or
from 10⁶ draws, not from the seed's sample). Loose is physical limits: height 1.2–2.2 m, shoulder 0.28–0.50 m, F0
60–400 Hz, gait 0.4–2.2 m/s, BMI 14–50, stride 0.4–1.1 m, head 0.12–0.18 m, hue components −1 to 1, lightness 0–1.
**N counts features**, and hue counts once, as two sensors.

**Within-person noise** σ_w ∈ {0, 0.05, 0.1, 0.2, 0.4} of each feature's between-person SD, Gaussian, per frame.
σ_w = 0 is the positive control.

**Stress, as a factor:** on return encounters, clothing is redrawn.

**Twins, as a factor** (0% or 20% of P, rounded down to whole pairs, so P = 5 has 0 or 1 pair), counted inside P. A twin is a partner plus N(0, 0.25 SD) per feature, each
clipped to 0.5 SD.

**Population** P ∈ {5, 20, 100, 500}, redrawn per seed. One observer `agent_id`. Each person is met K = 5 times in a
seeded order with no back-to-back repeats. The gap is the number of intervening encounters; clusters never expire.
Each encounter is 3 frames.

## 5. Grid, in stages, and seeds

A full cross of every factor in §3 and §4 is about 150,000 online cells × 50 seeds, too large to run. So the stages
cross the factors that interact, and sweep the rest one at a time from a stated centre.

The **threshold** grid is {0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99}. Each cell runs 50 seeds from
one `numpy.random.Generator`, seeded from the cell's index.

- **Stage 1, offline geometry (L-features, L-encoding), fully crossed:** N × ranges × σ_w × twins × stress × name set
  {a, b, c, d, e} × threshold, plus the N = 6 ablations and 20 random feature subsets of size 6. These runs are cheap. They give the cos distributions, AUC and d′, and
  the region rows 1 and 2 of §7 test.
- **Stage 2, online (L-online-ideal, L-shipped):**
  - The **centre** is N = 6, tight ranges, σ_w = 0.1, P = 20, no stress, twins 20%, name set A, normalized inputs,
    `min_delta` 0.05 and a running centroid. It is A-person's easy corner by the preview, so the EC's mechanisms are
    not crossed only there.
  - **The mechanisms, crossed over the corners that stress them:** arm {A-person, A-world} × threshold × centroid
    {running, frozen} × `min_delta` {0.05, 0} × input units {physical, normalized} × ranges {tight, loose} × σ_w
    {0.1, 0.4} × P {20, 100}, at E = 6 for A-world, about 1,280 cells. The cache interacts with ranges by the code (on normalized inputs,
    loose ranges shrink every delta), and centroid drift grows with P.
  - **One at a time from the centre, at every threshold:** N, E (for A-world), P {5, 500}, stress, twins, name set,
    and a fixed place per person (the #1810 vendor case, A-world only).
- **Stage 3, interactions Stage 2 shows.** A factor level triggers if it changes its cell's §7 reading, or moves
  either median pairwise rate outside the centre's 10th–90th seed range, at the centre's held-out threshold. A
  triggered factor is crossed with ranges, σ_w and the mechanisms. The rule is fixed now. Which factors trigger
  comes from Stage 2's data, and every Stage 2 comparison that was tested is reported, triggered or not.
- The full set of stages runs with no cut for time (owner, 2026-11-25). Stage 2's wall time is measured on the
  centre's first cell before the rest is scheduled. If one stage would take more than a day, its plan comes back to
  the owner before it runs.
- **A5.** A gain-on A-person cell at a threshold other than 0.85 is Maxim's A5. It is run and reported, and labelled
  as contradicting Maxim's recorded finding.

## 6. Metrics, fixed now

**Primary, pairwise** (comparable with per-pair human decisions):
- **False-match rate:** the share of pairs of different people whose encounters share a cluster.
- **Miss rate:** the share of a person's return encounters that land outside the cluster of their first resolved
  encounter. Returns before it count as misses.

**Threshold-free:** within-person and between-person cos distributions on `_sensor_embed`, AUC and d′.

**Secondary, per person:** merge, split, return recognition and clusters per person. They grow with P, so they're
reported as such, never compared with the human reference.

**Ties:** an encounter's cluster is its 3 frames' modal cluster, needing at least 2 of 3. An encounter with no
majority is unresolved: a miss on a return encounter, no cluster on a first one, and the tie rate is reported. A
`None` return (gain, a resting reading) counts as no cluster and is reported separately.

**Determinism:** reruns of a seed must give the same partition (node ids are `uuid4`, so partitions are compared,
not ids).

**Controls:**
- **Floor, which can fail:** a no-identity arm, with features redrawn per encounter, checked at the centre only.
  Its median pairwise rates must lie within the label-permutation null's 2.5th–97.5th percentile, and its median miss
  rate must be ≥ 0.5 at the centre's threshold. If the floor shows recognition, the metric or the pipeline leaks identity, and the run is void.
- **Positive:** at σ_w = 0, the miss rate of L-encoding, L-online-ideal and A-person's L-shipped (frozen centroid,
  `min_delta` 0) must be 0. The running centroid, the cache and A-world at σ_w = 0 are reported as results, not
  checked.
- **Published edge cases:** an all-split run and an all-merge run, scored by the same code, with their values in
  the results.
- If a control fails, the run is void.

These metrics resemble L11's, but they aren't the same and aren't compared with its numbers.

## 7. The decision, written before the run

**The human band** is per-pair error on unfamiliar-face matching under good viewing, 10–20% (reviews citing Megreya
& Burton 2006, who report about 82% hits on pairs). It was checked only through citing papers (2026-11-25) and is
indicative. Reviews also report mismatch accuracy near 50% under sustained matching. The GFMT's figures weren't
found and aren't used.

**"Meets the human pairwise band"** means: on seeds 25–49, the median false-match rate and the median miss rate are
both ≤ 0.20, at the pair §3 selects. **"Meets well"** means the same at ≤ 0.10. The sources give a hit rate, so the
false-match bar is an assumption. A pairwise bar is weak for a game: a false-match of 0.20 puts about 99% of people
in a shared cluster at P = 20 (about 86% at 0.10). So every cell prints its per-person merge rate beside the
pairwise rates. **The game bar** (owner, 2026-11-25): on seeds 25–49, at the same threshold pair, the median per-person merge rate
is ≤ 0.10 and the median miss rate ≤ 0.20, at P = 20, the vendor's regulars. P = 100 is reported against it too.
Rows 5 and 6 are read against both bars, and the results say which each cell meets.

**The reading is a map, not one verdict.** §7 is applied per condition (N, ranges, σ_w, P, stress, twins), and the
results show the map. A cell with no online run can read only rows 1 and 2, and is marked "offline". In each
condition, the first row that holds is the reading:

| # | Holds when | Reading | Next |
|---|---|---|---|
| 1 | L-features doesn't meet | our features are too few or too similar | ours: richer features before asking Maxim anything |
| 2 | L-features meets; L-encoding doesn't | Maxim's encoding limits person features | a pushback on the encoder, with the cos distributions |
| 3 | L-encoding meets; A-person's L-online-ideal doesn't | online leader clustering is the limit (order, prototypes) | a finding on the EC's online decision |
| 4 | L-online-ideal meets; A-person's L-shipped doesn't | Maxim's online mechanisms are the limit | a pushback naming the mechanism (centroid, cache, units) that moves it |
| 5 | A-person's L-shipped meets the band only away from 0.85 | it meets the human band (and the game bar, if so) with its own threshold | #1810 Q3 with numbers: a person encoder with its own threshold |
| 6 | A-person's L-shipped meets the band at 0.85 | it meets the band as configured | report the region |
| 7 | none of the above (e.g. L-shipped meets where L-online-ideal doesn't) | unexpected | reported as such, with the cells; no claim is made from it |

**A-world** is read on the same rows in a column of its own. If the as-shipped cell fails where A-person passes,
that is the case for the Maxim change. No outcome is a failure of the run, unless a control fails.

## 8. Mechanics

- Maxim from a local clone at `0dd412e4` (detached), in its own venv under `.worktrees/_tools/`. Maxim's tree is
  never edited. Fallback endpoints point at a closed local port.
- Probe code at `spikes/person_reid_probe/` on `phase1/slice2-design`, ruff-clean. Results (per-cell CSV and a
  summary) go in `docs/design/research/person_reid_probe/results.md`, with the commit, the Maxim revision, the seeds
  and the wall time.
- No time box (owner, 2026-11-25). The run goes through the shared-machine waiter (Maxim's `box_quiet.py`). A lesson
  waits for step 4 (record files). Posting to #1810 waits for the results' own review.

## 9. Known limits, stated now

- The features are synthetic and our choice. A good result says the EC can separate people given these features,
  not that a sensor will deliver them.
- Frames are independent draws. Real frames correlate, so the cache fires more often than here.
- One appearance channel. Voice and appearance would be separate in Maxim; here they're one.
- The preview in §2 means the threshold region isn't a blind prediction, though the online EC's behaviour is.

## 10. Amendments (after Stage 1, before Stage 2)

Each amendment was ruled by the owner and recorded before the data it changes was run. Stage 1 is rerun under them.

- **A1, the game bar and twins** (owner, 2026-11-25). Stage 1 showed the §7 game bar can't be met in any twins cell
  by construction: twins merge at every useful threshold, and two merged pairs are 0.20 of P = 20. The game bar
  is read on people outside a twin pair: the median share of them who share a cluster with anyone (a twin
  included) at P = 20 is ≤ 0.10, with median miss ≤ 0.20. Twin confusion (twin false-match) is reported beside
  it, and merge counting everyone stays in the results.
- **A2, the fine grid's top** (owner, 2026-11-25). The fine selection declared before Stage 1 (0.500–0.995 in
  0.005 steps) put the encoding's pair at its top in 157 cells. It runs to 0.999: 0.996, 0.997, 0.998, 0.999.
  (Its last sentence, "Stage 2's online layers use the same grid", was the author's, not the owner's ruling, and
  A4 replaces it.)
- **Disclosed:** §8 says the run goes through the shared-machine waiter. Stage 1 at `0829865` was run directly at
  `nice 15` instead. The outputs are deterministic, so the numbers don't depend on it. Every later run goes through
  the waiter.

Stage 2's code review raised four questions, and its first end-to-end run a fifth. The owner ruled them on
2026-11-25, before Stage 2 ran. A5 is skipped as a name, since §5 uses it for Maxim's A5.

- **A3, the positive control online.** With frozen prototypes, a person whose first frame joins another's
  cluster can move when a closer prototype appears later. So even at σ_w = 0, misses appear at 0.70–0.97, in
  both L-online-ideal and Maxim's EC (0.04–0.10 on one seed). The control is read at each layer's selected
  pairs: miss 0 on every reported seed, or the run is void. The pairs are those each layer selects on the
  centre (owner, 2026-11-25), since pairs selected on the control's own zero-noise seeds would be nearly
  self-fulfilling. The control's own pairs are reported. The fixed 0.85 pair isn't checked. Misses at other thresholds are reported as a finding
  about online leader clustering. **Disclosed:** at the first end-to-end run, the control cell carried the
  centre's 20% twins (the author's choice, which the protocol doesn't specify). It failed on 1 of 25 reported
  seeds at 0.98: a person first joined a stranger's cluster, then moved to their twin's once the twin appeared.
  Without twins, the same thresholds gave 0 misses on all 50 seeds in both layers. The owner ruled that the
  control runs with twins 0%. A twin is a second near-identical person, which is crowding, not a pipeline
  fault. The twins version is run and reported as a finding.
- **A4, the shipped grid.** L-shipped runs §5's grid plus 0.996–0.999, about 22 h measured. L-online-ideal runs
  all 114. Both layers get the protocol selection and this extended one, so rows 3 and 4 compare like with like.
- **A6, A-world's centre.** A-world's centre and one-at-a-time sweeps are A-world as Maxim ships it: frozen
  centroid, physical units, `min_delta` 0.05, gain on, E = 6. The mechanism cross is unchanged.
- **A7, the miss rule.** §6 as written: returns before the first resolved encounter miss, and that encounter
  itself doesn't. The stricter count, which also counts it, is a labelled diagnostic.
- **Floor control, as §6 states it:** both median pairwise rates, false-match and miss, are checked against the
  permutation null, along with miss ≥ 0.5, at the centre's protocol pair. Stage 2's first draft checked
  false-match only.

**Rulings during Stage 2, no amendment** (owner, 2026-11-26). The author had seen 140 of Stage 2's 160 cells when
these questions were asked; both rulings keep the text as written.
- **Row 7 stays literal.** Under "the first row that holds", a cell whose L-online-ideal fails reads row 3 even
  when L-shipped meets, which is row 7's own example, so row 7 is unreachable. The reading keeps row 3, and those
  cells are flagged and explained in the results (`read_stage2.py`, `row7_example`).
- **The Stage 3 trigger as written.** "The centre's held-out threshold" is read as both members of the centre's
  extended pair, in both layers; a level triggers if its reading changes or any of those medians falls outside the
  centre's 10th–90th seed range. No effect-size floor is added.

**Ruling after Stage 2: one triggered level not run** (owner, 2026-11-26). This departs from §5, which crosses every
triggered level. The ruling came after all 160 cells were read: 12 levels triggered, and Stage 3 came to 235
process-hours. Stage 3 runs the 10 levels below P = 500, then A-person's P = 500 (`stage3/triggers.json`). A-world's
P = 500 is not run. It read the centre's row 3 and triggered only by a median miss of 0.717 against the centre's
0.703 upper limit, at about 94 process-hours. The results report it as triggered and not crossed.

**Rulings after the review of the Stage 2 and 3 readers** (owner, 2026-11-26; the review is in
`docs/design/reviews/person_reid_probe/stage3_scripts_*.md`).
- **Row 3 reads L-online-ideal on its fine selection**, as L-encoding is read (Stage 1's fine row): like with like.
  Rows 4 to 6 keep the extended selection (A4). On the extended grid, 8 person cells read row 3 only because
  nothing lies between 0.90 and 0.95; row 7's examples go from 8 to 3.
- **No Stage 2 cell is reused in Stage 3.** The one cell a level shares with Stage 2 is the draw that triggered it,
  so Stage 3 reruns those 11 cells on its own seeds.
- **"A fixed place per person" (§5) is not the #1810 vendor case.** It ties the environment to identity, and is
  reported as "a place per person". One place for everyone is run as one Stage 2 cell (`oat:place=shared`). Its
  environment is static, so it is the vendor's best case: in #1810's scenario the world channel changes between
  encounters (the fire is put out). It triggered; it isn't crossed unless the owner rules so.
- **A-world's encoding is checked offline**, as a labelled diagnostic beside its reading, since Stage 1 has no
  environment and an A-world encoding failure reads row 3. Its cost comes to the owner before it runs.
- **World P = 500 stays not run.** The 94 process-hours it was ruled on were estimated at Stage 2's load. Stage 3's
  first 68 cells ran at 0.48 of the estimate, about 45 process-hours for this level; the owner has been told.
- **The vendor level is crossed** (owner, 2026-11-26): `world place=shared`'s 32 cells run as their own Stage 3
  directory (`stage3_vendor/`), since the main run's plan is fixed while it runs; seeds come from each cell's
  description, so they are the cells the main plan would have run.
